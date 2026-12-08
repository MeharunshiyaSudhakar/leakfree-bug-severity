"""Paired bootstrap: calibrated linear models vs every transformer run, on identical temporal test rows.

  python scripts/paired_vs_linear.py --root <dir containing runs/m2, results_kaggle and the module-1 splits>
Alignment: results_kaggle/temporal_predictions.npz is in temporal-test order (time, report_id); the module-1
splits/test.parquet holds report_ids in that same order (checked via labels). Each transformer predictions.csv is
re-indexed onto that order by report_id. Prints A-minus-B differences with 95% CIs (A = linear model)."""
import argparse, glob, json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ordtriage import metrics as M

ap = argparse.ArgumentParser()
ap.add_argument("--root", required=True); ap.add_argument("--n-boot", type=int, default=2000)
ap.add_argument("--out", default="paired_vs_linear.json")
ap.add_argument("--npz"); ap.add_argument("--test"); ap.add_argument("--runs", help="glob for transformer predictions.csv files")
a = ap.parse_args()
R = a.root
npz = np.load(a.npz or glob.glob(f"{R}/**/results_kaggle/temporal_predictions.npz", recursive=True)[0])
test = pd.read_parquet(a.test or [p for p in glob.glob(f"{R}/**/test.parquet", recursive=True) if "m1" in p or "splits" in p][0])
y = npz["y_true"]
assert len(test) == len(y) and (test["severity"].to_numpy() == y).all(), "split order mismatch between npz and test.parquet"
ids = test["report_id"].astype(str).to_numpy()
runs = sorted(glob.glob(a.runs) if a.runs else glob.glob(f"{R}/**/runs/m2/*/seed*/predictions.csv", recursive=True))
print(f"test rows {len(y):,}; transformer prediction files: {len(runs)}")
fns = {"macro_f1": lambda t, p: M.fast_metrics(t, p)["macro_f1"], "qwk": lambda t, p: M.fast_metrics(t, p)["qwk"],
       "mae": lambda t, p: M.fast_metrics(t, p)["mae"]}
out = {"n_test": int(len(y)), "linear": {}, "transformer": {}, "paired": {}}
for L in ["ordinal-unbal-cal", "nominal-bal-cal", "nominal-unbal-raw"]:
    out["linear"][L] = M.fast_metrics(y, npz[L])
for f in runs:
    name = "/".join(Path(f).parts[-3:-1])
    d = pd.read_csv(f, dtype={"report_id": str}).set_index("report_id").reindex(ids)
    assert d["sev_pred"].notna().all(), f"{name}: rows missing"
    assert (d["sev_true"].to_numpy() == y).all(), f"{name}: label mismatch"
    p = d["sev_pred"].to_numpy().astype(int)
    out["transformer"][name] = M.fast_metrics(y, p)
    for L in ["ordinal-unbal-cal", "nominal-unbal-raw"]:
        out["paired"][f"{L} vs {name}"] = {k: M.paired_bootstrap_diff(y, npz[L], p, fn, a.n_boot) for k, fn in fns.items()}
Path(a.out).write_text(json.dumps(out, indent=1))
for L, m in out["linear"].items():
    print(f"LIN {L:18s} F1 {m['macro_f1']:.4f} QWK {m['qwk']:.4f} MAE {m['mae']:.4f}")
for n, m in out["transformer"].items():
    print(f"TRF {n:22s} F1 {m['macro_f1']:.4f} QWK {m['qwk']:.4f} MAE {m['mae']:.4f}")
for k, v in out["paired"].items():
    print("PAIR " + k + "  " + "  ".join(f"{q}:{v[q]['diff']:+.4f}[{v[q]['ci_low']:+.4f},{v[q]['ci_high']:+.4f}]p={v[q]['p']:.4f}" for q in fns))
for group in sorted({n.split('/')[0] for n in out["transformer"]}):
    ds = [out["paired"][f"ordinal-unbal-cal vs {n}"]["macro_f1"]["diff"] for n in out["transformer"] if n.startswith(group + "/")]
    print(f"SEEDS ordinal-unbal-cal minus {group}: Macro-F1 diffs {['%+.4f' % x for x in ds]} (linear better in {sum(x > 0 for x in ds)}/{len(ds)})")
