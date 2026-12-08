"""Module 2: train the ordinal multi-task model (GPU: Kaggle / Colab).

Proposed model:
  python scripts/train_multitask.py --splits runs/m1_temporal/splits --out runs/m2/ord_mt --seeds 0 1 2 3 4
Ablations (each flag changes ONE thing):
  --no-ordinal            nominal softmax severity head
  --tasks severity        single-task severity   (or: --tasks component)
  --balance none|cb       class-balanced loss weights for severity
  --logit-adjust 1.0      logit-adjusted loss for component (tau)
  --calibrate             tune severity class-bias on VAL, apply to TEST
  --max-length 128|256|512
"""
from __future__ import annotations
import argparse, json, random, sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ordtriage import metrics as M, ordinal as O
from ordtriage.data import OTHER


def set_seed(s):
    import torch
    random.seed(s); np.random.seed(s); torch.manual_seed(s); torch.cuda.manual_seed_all(s)


def encode(tok, texts, max_len):
    return tok(list(texts), truncation=True, max_length=max_len, padding=False)


def batches(enc, y_sev, y_comp, idx, bs, device):
    import torch
    for i in range(0, len(idx), bs):
        b = idx[i:i + bs]
        feats = tok_pad(enc, b)
        out = {k: v.to(device) for k, v in feats.items()}
        out["y_sev"] = torch.tensor(y_sev[b], device=device)
        out["y_comp"] = torch.tensor(y_comp[b], device=device)
        yield out


_TOK = None
def tok_pad(enc, b):
    return _TOK.pad({"input_ids": [enc["input_ids"][i] for i in b],
                     "attention_mask": [enc["attention_mask"][i] for i in b]}, return_tensors="pt")


def predict(model, enc, y_sev, y_comp, bs, device, ordinal, tasks):
    import torch
    model.eval()
    idx = np.arange(len(y_sev))
    sev_logits, comp_logits = [], []
    with torch.no_grad():
        for b in batches(enc, y_sev, y_comp, idx, bs, device):
            out = model(b["input_ids"], b["attention_mask"])
            if "severity" in tasks: sev_logits.append(out["severity"].float().cpu().numpy())
            if "component" in tasks: comp_logits.append(out["component"].float().cpu().numpy())
    res = {}
    if sev_logits:
        L = np.concatenate(sev_logits)
        if ordinal:
            res["sev_probs"] = O.corn_class_probs(L); res["sev_pred"] = O.corn_decode(L)
        else:
            e = np.exp(L - L.max(1, keepdims=True)); res["sev_probs"] = e / e.sum(1, keepdims=True)
            res["sev_pred"] = L.argmax(1)
    if comp_logits:
        res["comp_pred"] = np.concatenate(comp_logits).argmax(1)
    return res


def run_seed(a, seed, tr, va, te, vocab, device):
    import torch
    from transformers import get_linear_schedule_with_warmup
    from ordtriage.model import build_model, corn_loss
    import torch.nn.functional as F
    set_seed(seed)
    c2i = {c: i for i, c in enumerate(vocab + [OTHER])}
    ys = {n: (x["severity"].to_numpy(), x["component_g"].map(c2i).to_numpy()) for n, x in
          [("train", tr), ("val", va), ("test", te)]}
    enc = {n: encode(_TOK, x["text"], a.max_length) for n, x in [("train", tr), ("val", va), ("test", te)]}
    tasks = tuple(a.tasks)
    model = build_model(a.model, num_comp=len(c2i), ordinal=a.ordinal, tasks=tasks).to(device)
    sev_counts = np.bincount(ys["train"][0], minlength=3)
    comp_counts = np.bincount(ys["train"][1], minlength=len(c2i)) + 1
    w_sev = torch.tensor(O.class_balanced_weights(sev_counts), dtype=torch.float, device=device) if a.balance == "cb" else None
    adj = torch.tensor(a.logit_adjust * O.log_prior(comp_counts), dtype=torch.float, device=device)
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=0.01)
    steps = a.epochs * int(np.ceil(len(tr) / a.batch_size))
    sched = get_linear_schedule_with_warmup(opt, int(0.06 * steps), steps)
    scaler = torch.amp.GradScaler("cuda", enabled=device == "cuda")
    best, best_state, bad = -1, None, 0
    for ep in range(a.epochs):
        model.train(); idx = np.random.permutation(len(tr)); t0 = time.time()
        for b in batches(enc["train"], *ys["train"], idx, a.batch_size, device):
            with torch.autocast(device_type="cuda", enabled=device == "cuda"):
                out = model(b["input_ids"], b["attention_mask"])
            losses = {}
            if "severity" in tasks:
                lg = out["severity"].float()
                if a.ordinal:
                    sw = w_sev[b["y_sev"]] if w_sev is not None else None
                    losses["severity"] = corn_loss(lg, b["y_sev"], 3, sw)
                else:
                    losses["severity"] = F.cross_entropy(lg, b["y_sev"], weight=w_sev)
            if "component" in tasks:
                losses["component"] = F.cross_entropy(out["component"].float() + adj, b["y_comp"])
            loss = model.combine(losses)
            opt.zero_grad(set_to_none=True); scaler.scale(loss).backward()
            scaler.unscale_(opt); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(opt); scaler.update(); sched.step()
        pv = predict(model, enc["val"], *ys["val"], a.batch_size * 2, device, a.ordinal, tasks)
        score = np.mean([
            *( [M.nominal_metrics(ys["val"][0], pv["sev_pred"])["macro_f1"]] if "severity" in tasks else [] ),
            *( [M.nominal_metrics(ys["val"][1], pv["comp_pred"])["macro_f1"]] if "component" in tasks else [] )])
        print(f"seed {seed} ep {ep} val-score {score:.4f} ({time.time()-t0:.0f}s)", flush=True)
        if score > best:
            best, bad = score, 0
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
        else:
            bad += 1
            if bad >= a.patience: break
    model.load_state_dict(best_state)
    pv = predict(model, enc["val"], *ys["val"], a.batch_size * 2, device, a.ordinal, tasks)
    pt = predict(model, enc["test"], *ys["test"], a.batch_size * 2, device, a.ordinal, tasks)
    if a.calibrate and "severity" in tasks:
        bias = O.tune_class_bias(pv["sev_probs"], ys["val"][0])      # fitted on VAL only
        pt["sev_pred"] = O.apply_class_bias(pt["sev_probs"], bias)
    res = {"seed": seed, "best_val_score": float(best)}
    out_df = pd.DataFrame({"report_id": te["report_id"].to_numpy()})
    if "severity" in tasks:
        res["severity"] = M.ordinal_metrics(ys["test"][0], pt["sev_pred"])
        out_df["sev_true"], out_df["sev_pred"] = ys["test"][0], pt["sev_pred"]
    if "component" in tasks:
        res["component"] = M.nominal_metrics(ys["test"][1], pt["comp_pred"])
        out_df["comp_true"], out_df["comp_pred"] = ys["test"][1], pt["comp_pred"]
    return res, out_df


def main():
    global _TOK
    ap = argparse.ArgumentParser()
    ap.add_argument("--splits", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="distilroberta-base")
    ap.add_argument("--tasks", nargs="+", default=["severity", "component"])
    ap.add_argument("--ordinal", action=argparse.BooleanOptionalAction, default=True)
    ap.add_argument("--balance", choices=["none", "cb"], default="cb")
    ap.add_argument("--logit-adjust", type=float, default=0.0)
    ap.add_argument("--calibrate", action="store_true")
    ap.add_argument("--max-length", type=int, default=256)
    ap.add_argument("--epochs", type=int, default=6); ap.add_argument("--patience", type=int, default=2)
    ap.add_argument("--batch-size", type=int, default=32); ap.add_argument("--lr", type=float, default=3e-5)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--max-train-rows", type=int, default=0, help="subsample for quick tests")
    a = ap.parse_args()
    import torch
    from transformers import AutoTokenizer
    device = "cuda" if torch.cuda.is_available() else "cpu"
    sp = Path(a.splits)
    tr, va, te = (pd.read_parquet(sp / f"{n}.parquet") for n in ("train", "val", "test"))
    if a.max_train_rows:
        tr = tr.sample(min(a.max_train_rows, len(tr)), random_state=0)
    vocab = json.loads((sp.parent / "component_vocab.json").read_text())
    _TOK = AutoTokenizer.from_pretrained(a.model)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / "config.json").write_text(json.dumps(vars(a), indent=2))
    all_res = []
    for s in a.seeds:
        res, preds = run_seed(a, s, tr, va, te, vocab, device)
        (out / f"seed{s}").mkdir(exist_ok=True)
        preds.to_csv(out / f"seed{s}" / "predictions.csv", index=False)
        (out / f"seed{s}" / "metrics.json").write_text(json.dumps(res, indent=2))
        all_res.append(res)
    summ = {}
    for t in ("severity", "component"):
        if t in a.tasks:
            summ[t] = {k: {"mean": float(np.mean([r[t][k] for r in all_res])),
                           "sd": float(np.std([r[t][k] for r in all_res], ddof=1)) if len(all_res) > 1 else 0.0}
                       for k in all_res[0][t] if k != "per_class_recall"}
    (out / "summary.json").write_text(json.dumps(summ, indent=2))
    print(json.dumps(summ, indent=2))


if __name__ == "__main__":
    main()
