"""How much does the evaluation protocol inflate severity-prediction scores?  (RQ: protocol effect)

Same data, same models (TF-IDF + linear SVMs, C and calibration chosen on validation), same 70/10/20 sizes,
three protocols:
  random_dup   : random stratified split, exact-duplicate texts KEPT   (common practice in published work)
  random_dedup : random stratified split after exact-duplicate removal
  temporal     : oldest 70% train / next 10% val / newest 20% test, after duplicate removal (our protocol)
Random protocols are repeated over several seeds; the spread is reported. For random_dup the test set is
also scored separately on rows whose text also occurs in train ('seen') and rows that do not ('unseen').

  python scripts/split_inflation.py --data data/bugsrepo.csv --out results_bugsrepo --seeds 0 1 2
Writes <out>/split_inflation.json and prints a table. Test sets differ between protocols, so differences
are differences of scores, not paired tests; the seed spread shows how much random splits vary."""
from __future__ import annotations
import argparse, json, sys, time
from pathlib import Path
import numpy as np
from sklearn.model_selection import train_test_split
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ordtriage import data as D, metrics as M, linear as L

SHOW = ["majority", "nominal-unbal-raw", "nominal-unbal-cal", "ordinal-unbal-cal", "nominal-bal-cal", "ordinal-bal-cal"]


def random_split(df, seed, val_frac=0.1, test_frac=0.2):
    tr_va, te = train_test_split(df, test_size=test_frac, stratify=df["severity"], random_state=seed)
    tr, va = train_test_split(tr_va, test_size=val_frac / (1 - test_frac), stratify=tr_va["severity"], random_state=seed)
    return tr.copy(), va.copy(), te.copy()


def run(tr, va, te):
    vec = L.word_tfidf(); Xtr = vec.fit_transform(tr["text"]); Xva = vec.transform(va["text"]); Xte = vec.transform(te["text"])
    preds, info = L.fit_predict_tuned(Xtr, tr["severity"].to_numpy(), Xva, va["severity"].to_numpy(), Xte)
    return preds


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--seeds", type=int, nargs="*", default=[0, 1, 2])
    a = ap.parse_args()
    raw = D.load_table(a.data)
    dup, rep_dup = D.prepare(raw, dedupe=False)
    ded, rep_ded = D.prepare(raw, dedupe=True)
    res = {"data": a.data, "rows_with_duplicates": len(dup), "rows_deduplicated": len(ded),
           "duplicate_rows": len(dup) - len(ded), "runs": []}
    print(f"rows with duplicates {len(dup):,}; after dedupe {len(ded):,} ({len(dup)-len(ded):,} duplicate rows)", flush=True)

    def record(protocol, seed, tr, va, te, preds, extra=None):
        yte = te["severity"].to_numpy()
        r = {"protocol": protocol, "seed": seed, "n": [len(tr), len(va), len(te)],
             "methods": {n: M.fast_metrics(yte, preds[n]) for n in SHOW}}
        if extra: r.update(extra)
        res["runs"].append(r)
        print(f"{protocol:13s} seed={seed}: " + "  ".join(f"{n}={r['methods'][n]['macro_f1']:.3f}" for n in SHOW[1:4]), flush=True)

    t0 = time.time()
    for s in a.seeds:
        tr, va, te = random_split(dup, s)
        preds = run(tr, va, te)
        seen = te["text_key"].isin(set(tr["text_key"])).to_numpy()
        yte = te["severity"].to_numpy()
        extra = {"test_share_seen_in_train": float(seen.mean()),
                 "seen_subset": {n: M.fast_metrics(yte[seen], preds[n][seen]) for n in SHOW[1:]} if seen.sum() > 50 else None,
                 "unseen_subset": {n: M.fast_metrics(yte[~seen], preds[n][~seen]) for n in SHOW[1:]}}
        record("random_dup", s, tr, va, te, preds, extra)
        tr, va, te = random_split(ded, s)
        record("random_dedup", s, tr, va, te, run(tr, va, te))
    tr, va, te = D.temporal_split(ded, 0.1, 0.2)
    D.assert_no_leakage(tr, va, te, mode="temporal")
    record("temporal", None, tr, va, te, run(tr, va, te))

    summ = {}
    for p in ["random_dup", "random_dedup", "temporal"]:
        rs = [r for r in res["runs"] if r["protocol"] == p]
        summ[p] = {n: {m: {"mean": float(np.mean([r["methods"][n][m] for r in rs])),
                           "min": float(np.min([r["methods"][n][m] for r in rs])),
                           "max": float(np.max([r["methods"][n][m] for r in rs]))}
                       for m in ["macro_f1", "qwk", "mae", "accuracy"]} for n in SHOW}
    res["summary"] = summ
    res["seconds"] = round(time.time() - t0, 1)
    Path(a.out).mkdir(parents=True, exist_ok=True)
    (Path(a.out) / "split_inflation.json").write_text(json.dumps(res, indent=1))
    print("\nMacro-F1 mean over seeds [min, max]")
    print(f"{'method':20s}" + "".join(f"{p:>26s}" for p in summ))
    for n in SHOW:
        print(f"{n:20s}" + "".join(f"{summ[p][n]['macro_f1']['mean']:>12.3f} [{summ[p][n]['macro_f1']['min']:.3f},{summ[p][n]['macro_f1']['max']:.3f}]" for p in summ))
    sh = [r["test_share_seen_in_train"] for r in res["runs"] if r["protocol"] == "random_dup"]
    print(f"\nrandom_dup: share of test rows whose exact text is also in train: {np.mean(sh):.3f}")
    print("done in", res["seconds"], "s")


if __name__ == "__main__":
    main()
