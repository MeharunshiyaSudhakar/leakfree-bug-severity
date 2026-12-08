"""Module 3: real experiments with CPU methods (ordinal vs nominal x balance x calibration).

  python scripts/run_module3.py temporal --data data/msr2013.csv --out results
  python scripts/run_module3.py lopo     --data data/msr2013.csv --out results [--folds PDE CDT]
  python scripts/run_module3.py report   --out results
All numbers in results/RESULTS.md are generated from the JSON files - nothing is typed by hand."""
from __future__ import annotations
import argparse, json, sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ordtriage import data as D, metrics as M, linear as L

KEY_PAIRS = [("ordinal-bal-cal", "nominal-unbal-raw"), ("ordinal-bal-cal", "nominal-bal-raw"),
             ("ordinal-bal-cal", "nominal-bal-cal"), ("ordinal-bal-raw", "nominal-bal-raw"),
             ("nominal-bal-cal", "nominal-bal-raw"), ("ordinal-bal-cal", "ordinal-unbal-cal"),
             ("ordinal-bal-cal", "ridge-bal-cal")]


def load(a):
    df, rep = D.prepare(D.load_table(a.data))
    return df, rep


def cmd_temporal(a):
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    df, rep = load(a)
    tr, va, te = D.temporal_split(df, 0.1, 0.2)
    leak = D.assert_no_leakage(tr, va, te, mode="temporal")
    t0 = time.time()
    vec = L.word_tfidf(); Xtr = vec.fit_transform(tr["text"]); Xva = vec.transform(va["text"]); Xte = vec.transform(te["text"])
    ytr, yva, yte = (x["severity"].to_numpy() for x in (tr, va, te))
    preds, info = L.fit_predict_tuned(Xtr, ytr, Xva, yva, Xte)
    res = {"data_report": rep, "leakage": leak, "n": [len(tr), len(va), len(te)],
           "class_dist": {n: np.bincount(y, minlength=3).tolist() for n, y in [("train", ytr), ("val", yva), ("test", yte)]},
           "fit_seconds": round(time.time() - t0, 1), "calibration_info": info, "methods": {}, "paired": {}}
    for name, p in preds.items():
        res["methods"][name] = {"point": M.fast_metrics(yte, p), "ci": M.fast_bootstrap(yte, p, a.n_boot)}
        res["methods"][name]["mcc"] = float(__import__("sklearn.metrics", fromlist=["x"]).matthews_corrcoef(yte, p))
    for A, B in KEY_PAIRS:
        res["paired"][f"{A} vs {B}"] = M.fast_paired_diff(yte, preds[A], preds[B], a.n_boot)
    # global explanation: top terms of the two cumulative tasks (balanced linear SVMs)
    from sklearn.svm import LinearSVC
    terms = np.array(vec.get_feature_names_out()); res["top_terms"] = {}
    for k, label in [(0, "y>low (medium-or-high vs low)"), (1, "y>medium (high vs rest)")]:
        m = LinearSVC(C=0.5, class_weight="balanced").fit(Xtr, (ytr > k).astype(int))
        o = np.argsort(m.coef_[0])
        res["top_terms"][label] = {"toward_higher": terms[o[-15:]][::-1].tolist(), "toward_lower": terms[o[:15]].tolist()}
    np.savez_compressed(out / "temporal_predictions.npz", y_true=yte, **preds)
    (out / "temporal.json").write_text(json.dumps(res, indent=1))
    print("temporal done in", res["fit_seconds"], "s")
    for n, v in res["methods"].items():
        print(f'{n:20s} macroF1={v["point"]["macro_f1"]:.4f} qwk={v["point"]["qwk"]:.4f} mae={v["point"]["mae"]:.4f} acc={v["point"]["accuracy"]:.4f}')


def cmd_lopo(a):
    out = Path(a.out); (out / "lopo").mkdir(parents=True, exist_ok=True)
    df, _ = load(a)
    prods = a.folds or sorted(df["project"].unique())
    for P in prods:
        f = out / "lopo" / f"{P}.json"
        if f.exists() and not a.force:
            print("skip", P); continue
        t0 = time.time()
        tr, va, te = D.cross_project_split(df, [P], 0.1)
        leak = D.assert_no_leakage(tr, va, te, mode="cross_project", test_projects=[P])
        vec = L.word_tfidf(); Xtr = vec.fit_transform(tr["text"]); Xva = vec.transform(va["text"]); Xte = vec.transform(te["text"])
        yte = te["severity"].to_numpy()
        preds, info = L.fit_predict_tuned(Xtr, tr["severity"].to_numpy(), Xva, va["severity"].to_numpy(), Xte)
        r = {"project": P, "n_train": len(tr), "n_test": len(te), "test_class_dist": np.bincount(yte, minlength=3).tolist(),
             "leakage": leak["verdict"], "chosen_C": {n: v["C"] for n, v in info.items()}, "methods": {n: M.fast_metrics(yte, p) for n, p in preds.items()}}
        f.write_text(json.dumps(r, indent=1))
        print(f"{P}: n_test={len(te)} ordinal-bal-cal F1={r['methods']['ordinal-bal-cal']['macro_f1']:.3f} "
              f"nominal-unbal-raw F1={r['methods']['nominal-unbal-raw']['macro_f1']:.3f} ({time.time()-t0:.0f}s)", flush=True)


def cmd_rolling(a):
    out = Path(a.out); (out / "rolling").mkdir(parents=True, exist_ok=True)
    df, _ = load(a)
    for f in a.fracs:
        fp = out / "rolling" / f"train{int(f*100)}.json"
        if fp.exists() and not a.force:
            print("skip", f); continue
        t0 = time.time()
        tr, va, te = D.rolling_origin_split(df, f)
        leak = D.assert_no_leakage(tr, va, te, mode="temporal")
        vec = L.word_tfidf(); Xtr = vec.fit_transform(tr["text"]); Xva = vec.transform(va["text"]); Xte = vec.transform(te["text"])
        yte = te["severity"].to_numpy()
        preds, info = L.fit_predict_tuned(Xtr, tr["severity"].to_numpy(), Xva, va["severity"].to_numpy(), Xte)
        r = {"train_frac": f, "n": [len(tr), len(va), len(te)], "train_end": leak["train_end"], "test_start": leak["test_start"],
             "test_end": str(te["time"].max()), "test_class_dist": np.bincount(yte, minlength=3).tolist(),
             "methods": {n: M.fast_metrics(yte, p) for n, p in preds.items()}}
        fp.write_text(json.dumps(r, indent=1))
        print(f"train {f:.2f}: test {r['test_start'][:10]}..{r['test_end'][:10]} n={len(te)} "
              f"ordinal-unbal-cal F1={r['methods']['ordinal-unbal-cal']['macro_f1']:.3f} "
              f"nominal-unbal-raw F1={r['methods']['nominal-unbal-raw']['macro_f1']:.3f} ({time.time()-t0:.0f}s)", flush=True)


def cmd_mlp(a):
    out = Path(a.out); (out / "mlp").mkdir(parents=True, exist_ok=True)
    df, _ = load(a)
    # temporal
    if (not (out / "mlp" / "temporal.json").exists()) or a.force:
        tr, va, te = D.temporal_split(df, 0.1, 0.2); D.assert_no_leakage(tr, va, te, mode="temporal")
        vec = L.word_tfidf(30000); Xtr = vec.fit_transform(tr["text"]); Xva = vec.transform(va["text"]); Xte = vec.transform(te["text"])
        yte = te["severity"].to_numpy()
        preds, info = L.fit_predict_mlp(Xtr, tr["severity"].to_numpy(), Xva, va["severity"].to_numpy(), Xte)
        ref = np.load(out / "temporal_predictions.npz"); assert (ref["y_true"] == yte).all(), "row order mismatch"
        r = {"info": info, "methods": {n: {"point": M.fast_metrics(yte, p), "ci": M.fast_bootstrap(yte, p, a.n_boot)} for n, p in preds.items()}, "paired": {}}
        for n in preds:
            r["paired"][f"ordinal-unbal-cal vs {n}"] = M.fast_paired_diff(yte, ref["ordinal-unbal-cal"], preds[n], a.n_boot)
        (out / "mlp" / "temporal.json").write_text(json.dumps(r, indent=1))
        for n, v in r["methods"].items(): print(f"temporal {n}: F1={v['point']['macro_f1']:.4f} qwk={v['point']['qwk']:.4f} mae={v['point']['mae']:.4f} (epochs={info['epochs']})")
    for P in (a.folds or sorted(df["project"].unique())):
        fp = out / "mlp" / f"lopo_{P}.json"
        if fp.exists() and not a.force:
            print("skip", P); continue
        t0 = time.time()
        tr, va, te = D.cross_project_split(df, [P], 0.1)
        vec = L.word_tfidf(30000); Xtr = vec.fit_transform(tr["text"]); Xva = vec.transform(va["text"]); Xte = vec.transform(te["text"])
        yte = te["severity"].to_numpy()
        preds, info = L.fit_predict_mlp(Xtr, tr["severity"].to_numpy(), Xva, va["severity"].to_numpy(), Xte)
        fp.write_text(json.dumps({"project": P, "info": info, "methods": {n: M.fast_metrics(yte, p) for n, p in preds.items()}}, indent=1))
        print(f"{P}: mlp-cal F1={M.fast_metrics(yte, preds['mlp-cal'])['macro_f1']:.3f} ({time.time()-t0:.0f}s)", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["temporal", "lopo", "report", "rolling", "mlp"])
    ap.add_argument("--data"); ap.add_argument("--out", default="results")
    ap.add_argument("--n-boot", type=int, default=1000); ap.add_argument("--folds", nargs="*")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--fracs", type=float, nargs="*", default=[0.40, 0.55, 0.68, 0.80])
    ap.add_argument("--dataset", choices=["msr2013", "bugsrepo"], default="msr2013", help="only used by report")
    a = ap.parse_args()
    if a.cmd == "report":
        from make_report import build
        build(Path(a.out), a.dataset)
    else:
        {"temporal": cmd_temporal, "lopo": cmd_lopo, "rolling": cmd_rolling, "mlp": cmd_mlp}[a.cmd](a)
