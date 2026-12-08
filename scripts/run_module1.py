"""Module 1: audit -> clean -> leak-free split -> baselines.

Example (temporal):
  python scripts/run_module1.py --data data/combined_cleaned.parquet --out runs/m1_temporal
Example (cross-project):
  python scripts/run_module1.py --data ... --split cross_project --test-projects Papyrus TPTP --out runs/m1_cross
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ordtriage import data as D, baselines as B
from ordtriage.synthetic import make_synthetic


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", help="csv/parquet; omit with --synthetic for a smoke run")
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--out", required=True)
    ap.add_argument("--split", choices=["temporal", "cross_project"], default="temporal")
    ap.add_argument("--test-projects", nargs="*", default=[])
    ap.add_argument("--val-frac", type=float, default=0.1)
    ap.add_argument("--test-frac", type=float, default=0.2)
    ap.add_argument("--min-component-count", type=int, default=20)
    ap.add_argument("--models", nargs="*", default=["majority", "logreg", "linear_svc"])
    ap.add_argument("--n-boot", type=int, default=500)
    ap.add_argument("--targets", nargs="*", default=["severity", "component_g"])
    ap.add_argument("--component-with-product", action="store_true",
                    help="routing label = product::component (use for temporal splits when products pool; "
                         "meaningless for cross-project since test products are unseen)")
    ap.add_argument("--seed", type=int, default=0)
    for c in ["severity", "component", "project", "time", "id"]:
        ap.add_argument(f"--{c}-col")
    a = ap.parse_args()

    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    raw = make_synthetic() if a.synthetic else D.load_table(a.data)
    df, rep = D.prepare(raw, severity_col=a.severity_col, component_col=a.component_col,
                        project_col=a.project_col, time_col=a.time_col, id_col=a.id_col)
    if a.component_with_product:
        df["component"] = df["project"] + "::" + df["component"]
    if a.split == "temporal":
        tr, va, te = D.temporal_split(df, a.val_frac, a.test_frac)
        leak = D.assert_no_leakage(tr, va, te, mode="temporal")
    else:
        tr, va, te = D.cross_project_split(df, a.test_projects, a.val_frac)
        leak = D.assert_no_leakage(tr, va, te, mode="cross_project", test_projects=a.test_projects)
    vocab = D.fit_component_vocab(tr, a.min_component_count)
    tr, va, te = (D.apply_component_vocab(x, vocab) for x in (tr, va, te))
    rep["component_vocab_size"] = len(vocab)
    rep["val_component_in_vocab"] = float((va["component_g"] != D.OTHER).mean())
    rep["test_component_in_vocab"] = float((te["component_g"] != D.OTHER).mean())

    (out / "splits").mkdir(exist_ok=True)
    for name, x in [("train", tr), ("val", va), ("test", te)]:
        x.to_parquet(out / "splits" / f"{name}.parquet", index=False)
    (out / "component_vocab.json").write_text(json.dumps(vocab, indent=2))
    (out / "data_report.json").write_text(json.dumps(rep, indent=2, default=str))
    (out / "leakage_report.json").write_text(json.dumps(leak, indent=2, default=str))
    print("leakage:", leak["verdict"], "| rows:", rep["rows_out"], "| dups removed:", rep["duplicates_removed"])

    res = B.run_all(tr, te, out / "baselines", models=a.models, targets=tuple(a.targets), seed=a.seed, n_boot=a.n_boot)
    for r in res:
        m = r["metrics"]
        print(f'{r["target"]:12s} {r["model"]:11s} macroF1={m["macro_f1"]:.4f} acc={m["accuracy"]:.4f}'
              + (f' qwk={m["qwk"]:.4f} mae={m["mae"]:.4f}' if "qwk" in m else ""))


if __name__ == "__main__":
    main()
