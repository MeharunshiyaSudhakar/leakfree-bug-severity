"""Paired significance between two runs on identical test rows.
  python scripts/compare_runs.py --a runs/m2/ord_mt/seed0/predictions.csv --b runs/m1_temporal/baselines/logreg/severity/predictions.csv
Handles both baseline format (y_true,y_pred) and Module-2 format (sev_true,sev_pred)."""
import argparse, json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ordtriage import metrics as M


def load(p, task):
    d = pd.read_csv(p)
    if "y_true" in d:
        return d.set_index("report_id")[["y_true", "y_pred"]]
    t, q = {"severity": ("sev_true", "sev_pred"), "component": ("comp_true", "comp_pred")}[task]
    return d.set_index("report_id")[[t, q]].rename(columns={t: "y_true", q: "y_pred"})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True); ap.add_argument("--b", required=True)
    ap.add_argument("--task", choices=["severity", "component"], default="severity")
    ap.add_argument("--n-boot", type=int, default=2000)
    a = ap.parse_args()
    A, B = load(a.a, a.task), load(a.b, a.task)
    common = A.index.intersection(B.index)
    assert len(common) == len(A) == len(B), "runs do not cover identical rows"
    A, B = A.loc[common], B.loc[common]
    assert (A["y_true"].to_numpy() == B["y_true"].to_numpy()).all(), "label mismatch -> different splits/encodings"
    fns = {"macro_f1": lambda y, p: M.nominal_metrics(y, p)["macro_f1"]}
    if a.task == "severity":
        fns["qwk"] = lambda y, p: M.ordinal_metrics(y, p)["qwk"]
        fns["neg_mae"] = lambda y, p: -M.ordinal_metrics(y, p)["mae"]
    print(json.dumps({k: M.paired_bootstrap_diff(A["y_true"], A["y_pred"], B["y_pred"], f, a.n_boot)
                      for k, f in fns.items()}, indent=2))


if __name__ == "__main__":
    main()
