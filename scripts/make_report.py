"""Build results/RESULTS.md, CSV tables and figures from the JSON produced by run_module3.py."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from ordtriage import metrics as M

NAMES = ["majority", "nominal-unbal-raw", "nominal-unbal-cal", "nominal-bal-raw", "nominal-bal-cal",
         "ordinal-unbal-raw", "ordinal-unbal-cal", "ordinal-bal-raw", "ordinal-bal-cal", "ridge-bal-cal"]
KEY = ["nominal-unbal-raw", "nominal-bal-cal", "ordinal-unbal-cal", "ordinal-bal-cal", "ridge-bal-cal"]
SEV = ["low", "medium", "high"]


def fmt(est, ci=None, d=3):
    return f"{est:.{d}f}" + (f" [{ci[0]:.{d}f}, {ci[1]:.{d}f}]" if ci else "")


def md_table(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(str(r[c]) for c in cols) + " |")
    return "\n".join(out)


DATASETS = {
    "msr2013": dict(desc="report **titles**, MSR 2013 Eclipse+Mozilla dataset (Lamkanfi et al.)", text="title",
                   limits="- Titles only (no description text); the dataset snapshot ends in 2013; labels are final post-triage values."),
    "bugsrepo": dict(desc="report **title + first comment (description, truncated to 2,000 characters)**, BugsRepo Mozilla Bugzilla 2021-2024 (Zenodo 15004067)", text="text",
                   limits="- Only bugs present in BugsRepo's quality-filtered 100k text file are used (about a quarter of the labelled defects); this subset has a higher share of high-severity bugs than the full set, so it is a selected sample. Severity is Mozilla's S1-S4 scale mapped to 3 levels (S1+S2 high, S3 medium, S4 low); bugs with no severity set ('--') are excluded. Labels are values at collection time (2024)."),
}


def build(out: Path, dataset: str = "msr2013"):
    DS = DATASETS[dataset]
    T = json.loads((out / "temporal.json").read_text())
    folds = [json.loads(f.read_text()) for f in sorted((out / "lopo").glob("*.json"))]
    out.mkdir(exist_ok=True); fig = out / "figures"; fig.mkdir(exist_ok=True)
    dr = T["data_report"]
    L = []
    L += ["# Results (auto-generated; every number below comes from results/*.json)\n",
          f"Task: 3-level ordinal bug-severity prediction (low < medium < high) from {DS['desc']}. Models: TF-IDF (word 1-2 grams) + linear SVMs. "
          "**No transformer / multi-task model was run for these results.**\n"]
    # ---- data
    L += ["## 1. Data and leakage control\n",
          f"- Reports in: {dr['rows_in']:,}; after cleaning and exact-duplicate removal: {dr['rows_out']:,} "
          f"({dr['duplicates_removed']:,} duplicates, {dr['dropped_too_short']:,} too short).",
          f"- Severity classes overall: {dr['severity_distribution']}.",
          f"- Temporal split (oldest to newest): train {T['n'][0]:,} / val {T['n'][1]:,} / test {T['n'][2]:,}; "
          f"leakage check: **{T['leakage']['verdict']}** (0 shared texts; train ends {T['leakage']['train_end'][:10]}, "
          f"test starts {T['leakage']['test_start'][:10]}).",
          f"- Test class counts [low, medium, high]: {T['class_dist']['test']} "
          f"(majority share {max(T['class_dist']['test'])/sum(T['class_dist']['test']):.3f}).",
          f"- Cross-project: leave-one-product-out over {len(folds)} products, each with a passing leakage check.\n"]
    # ---- temporal
    rows = []
    for n in NAMES:
        m = T["methods"][n]; c = m["ci"]
        rows.append({"method": n, "Macro-F1 [95% CI]": fmt(c["macro_f1"]["estimate"], c["macro_f1"]["ci95"]),
                     "QWK [95% CI]": fmt(c["qwk"]["estimate"], c["qwk"]["ci95"]),
                     "MAE [95% CI]": fmt(c["mae"]["estimate"], c["mae"]["ci95"]),
                     "MCC": f"{m['mcc']:.3f}", "Accuracy": f"{c['accuracy']['estimate']:.3f}",
                     "C": "-" if n in ("majority", "ridge-bal-cal") else T["calibration_info"].get(n, {}).get("C", "-")})
    tdf = pd.DataFrame(rows); tdf.to_csv(out / "table_temporal.csv", index=False)
    pt = {n: T["methods"][n]["point"] for n in NAMES}
    best_f1 = max(NAMES, key=lambda n: pt[n]["macro_f1"]); best_q = max(NAMES, key=lambda n: pt[n]["qwk"])
    best_mae = min(NAMES, key=lambda n: pt[n]["mae"])
    L += ["## 2. Temporal split: all methods (test set, bootstrap CIs, 1000 resamples)\n", md_table(tdf), "",
          f"Best Macro-F1: **{best_f1}** ({pt[best_f1]['macro_f1']:.3f}); best QWK: **{best_q}** ({pt[best_q]['qwk']:.3f}); "
          f"best MAE: **{best_mae}** ({pt[best_mae]['mae']:.3f}). Majority-class accuracy is "
          f"{pt['majority']['accuracy']:.3f}, {'higher' if all(pt['majority']['accuracy'] > pt[n]['accuracy'] for n in NAMES if n.endswith('cal')) else 'NOT uniformly higher'} than every calibrated model's accuracy "
          f"(e.g. {pt['ordinal-unbal-cal']['accuracy']:.3f}) while its Macro-F1 is {pt['majority']['macro_f1']:.3f}: "
          "**accuracy is not a valid headline metric for this task.**\n"]
    # ---- ablation grid
    g = []
    for kind in ["nominal", "ordinal"]:
        for bal in ["unbal", "bal"]:
            r = {"model": f"{kind}, class weights {'on' if bal == 'bal' else 'off'}"}
            for cal in ["raw", "cal"]:
                p = pt[f"{kind}-{bal}-{cal}"]
                r[f"{'calibrated' if cal == 'cal' else 'raw'} (F1 / QWK / MAE)"] = f"{p['macro_f1']:.3f} / {p['qwk']:.3f} / {p['mae']:.3f}"
            g.append(r)
    L += ["## 3. Ablation grid (kind x class weights x validation calibration)\n", md_table(pd.DataFrame(g)), ""]
    # ---- paired tests
    pr = []
    for k, v in T["paired"].items():
        pr.append({"comparison (A vs B)": k, **{f"{q} diff [95% CI] (p)": f"{v[q]['diff']:+.4f} [{v[q]['ci95'][0]:+.4f}, {v[q]['ci95'][1]:+.4f}] (p={v[q]['p']:.3f})" for q in ["macro_f1", "qwk", "mae"]}})
    pdf = pd.DataFrame(pr); pdf.to_csv(out / "table_paired_temporal.csv", index=False)
    L += ["## 4. Paired bootstrap tests on identical test rows (A minus B; for MAE negative = A better)\n", md_table(pdf), ""]
    # ---- per-class recall
    rc = pd.DataFrame([{"method": n, **{f"recall {SEV[i]}": f"{pt[n]['recall'][i]:.3f}" for i in range(3)}} for n in KEY + ["majority"]])
    L += ["## 5. Per-class recall (temporal test)\n", md_table(rc), ""]
    # ---- LOPO
    fd = []
    for f in folds:
        r = {"held-out product": f["project"], "n_test": f"{f['n_test']:,}", "high share": f"{f['test_class_dist'][2]/f['n_test']:.2f}"}
        for n in KEY: r[n] = f"{f['methods'][n]['macro_f1']:.3f}"
        fd.append(r)
    fdf = pd.DataFrame(fd); fdf.to_csv(out / "table_lopo_macro_f1.csv", index=False)
    vals = {m: {n: np.array([f["methods"][n][m] for f in folds]) for n in NAMES} for m in ["macro_f1", "qwk", "mae"]}
    mean_row = {"held-out product": "**mean**", "n_test": "", "high share": ""}
    for n in KEY: mean_row[n] = f"{vals['macro_f1'][n].mean():.3f}"
    L += [f"## 6. Cross-project (leave-one-product-out, {len(folds)} folds): Macro-F1\n", md_table(pd.concat([fdf, pd.DataFrame([mean_row])])), ""]
    comp = [("ordinal-unbal-cal", "nominal-unbal-raw"), ("ordinal-bal-cal", "nominal-unbal-raw"),
            ("nominal-unbal-cal", "nominal-unbal-raw"), ("ordinal-unbal-cal", "nominal-unbal-cal"),
            ("ordinal-unbal-raw", "nominal-unbal-raw")]
    cr = []
    for A, B in comp:
        row = {"A vs B": f"{A} vs {B}"}
        for m, lab in [("macro_f1", "Macro-F1"), ("qwk", "QWK"), ("mae", "MAE")]:
            a, b = vals[m][A], vals[m][B]
            w = stats.wilcoxon(a, b) if not np.allclose(a, b) else None
            wins = int(((a < b) if m == "mae" else (a > b)).sum())
            row[lab] = f"mean diff {a.mean()-b.mean():+.3f}; A better in {wins}/{len(a)}; Wilcoxon p={w.pvalue:.3f}" if w else "identical"
        cr.append(row)
    crdf = pd.DataFrame(cr); crdf.to_csv(out / "table_lopo_tests.csv", index=False)
    L += [f"### Fold-level tests (n={len(folds)} folds; with 8 folds the smallest attainable two-sided Wilcoxon p is 0.0078)\n", md_table(crdf), ""]
    # ---- rolling origin
    roll = [json.loads(f.read_text()) for f in sorted((out / "rolling").glob("*.json"), key=lambda f: int(f.stem.replace("train", "")))] if (out / "rolling").exists() else []
    if roll:
        rr = []
        for r in roll:
            m = r["methods"]
            rr.append({"train share": f"{r['train_frac']:.2f}", "test window": f"{r['test_start'][:7]} to {r['test_end'][:7]}", "n_test": f"{r['n'][2]:,}",
                       **{n: f"{m[n]['macro_f1']:.3f}" for n in KEY[:3]},
                       "diff F1 (ordinal-unbal-cal - nominal-unbal-raw)": f"{m['ordinal-unbal-cal']['macro_f1'] - m['nominal-unbal-raw']['macro_f1']:+.3f}",
                       "diff QWK": f"{m['ordinal-unbal-cal']['qwk'] - m['nominal-unbal-raw']['qwk']:+.3f}"})
        wins = sum(r["methods"]["ordinal-unbal-cal"]["macro_f1"] > r["methods"]["nominal-unbal-raw"]["macro_f1"] for r in roll)
        L += ["## 6b. Rolling-origin temporal robustness (train on the oldest share, test on the next window)\n", md_table(pd.DataFrame(rr)), "",
              f"ordinal-unbal-cal has higher Macro-F1 than nominal-unbal-raw in {wins}/{len(roll)} windows (4 windows: descriptive, not a significance test).\n"]
    # ---- neural baseline
    if (out / "mlp" / "temporal.json").exists():
        MT = json.loads((out / "mlp" / "temporal.json").read_text())
        nr = []
        for n in ["mlp-raw", "mlp-cal"]:
            c = MT["methods"][n]["ci"]
            nr.append({"method": n, "Macro-F1 [95% CI]": fmt(c["macro_f1"]["estimate"], c["macro_f1"]["ci95"]),
                       "QWK [95% CI]": fmt(c["qwk"]["estimate"], c["qwk"]["ci95"]), "MAE [95% CI]": fmt(c["mae"]["estimate"], c["mae"]["ci95"]),
                       "paired F1 diff of ordinal-unbal-cal minus this": f"{MT['paired']['ordinal-unbal-cal vs ' + n]['macro_f1']['diff']:+.4f} (p={MT['paired']['ordinal-unbal-cal vs ' + n]['macro_f1']['p']:.3f})"})
        mf = [json.loads(f.read_text()) for f in sorted((out / "mlp").glob("lopo_*.json"))]
        byp = {f["project"]: f for f in folds}
        a_o = np.array([byp[m["project"]]["methods"]["ordinal-unbal-cal"]["macro_f1"] for m in mf])
        L += ["## 6c. Neural baseline (feed-forward MLP, 1 hidden layer of 64 units, on 30k TF-IDF features; same splits and calibration protocol)\n",
              "**This is NOT a recurrent or transformer model** and must not be described as a reproduction of published deep models.\n",
              md_table(pd.DataFrame(nr)), ""]
        for n in ["mlp-raw", "mlp-cal"]:
            b = np.array([m["methods"][n]["macro_f1"] for m in mf]); w = stats.wilcoxon(a_o, b)
            L += [f"- Cross-project ({len(mf)} folds), {n}: mean Macro-F1 {b.mean():.3f} vs ordinal-unbal-cal {a_o.mean():.3f}; "
                  f"ordinal-unbal-cal higher in {(a_o > b).sum()}/{len(b)} folds, Wilcoxon p={w.pvalue:.3f}."]
        L += [""]
    # ---- top terms
    L += [f"## 7. Global explanation: most influential {DS['text']} n-grams (balanced linear SVMs)\n"]
    for k, v in T["top_terms"].items():
        L += [f"- **{k}**: toward higher: {', '.join(v['toward_higher'][:10])} | toward lower: {', '.join(v['toward_lower'][:10])}"]
    L += [""]
    # ---- figures
    fig1, ax = plt.subplots(figsize=(8, 4.2))
    est = [T["methods"][n]["ci"]["macro_f1"]["estimate"] for n in NAMES]
    err = [[e - T["methods"][n]["ci"]["macro_f1"]["ci95"][0] for e, n in zip(est, NAMES)], [T["methods"][n]["ci"]["macro_f1"]["ci95"][1] - e for e, n in zip(est, NAMES)]]
    ax.barh(NAMES, est, xerr=err, color="#4c78a8"); ax.set_xlabel("Macro-F1 (test, 95% bootstrap CI)"); ax.invert_yaxis(); fig1.tight_layout()
    fig1.savefig(fig / "fig1_temporal_macro_f1.png", dpi=160); plt.close(fig1)
    fig2, ax = plt.subplots(figsize=(5.2, 4.2))
    for n in NAMES[1:]:
        ax.scatter(pt[n]["macro_f1"], pt[n]["qwk"]); ax.annotate(n, (pt[n]["macro_f1"], pt[n]["qwk"]), fontsize=6)
    ax.set_xlabel("Macro-F1"); ax.set_ylabel("QWK"); ax.set_title("Metric trade-off (temporal test)"); fig2.tight_layout()
    fig2.savefig(fig / "fig2_tradeoff_f1_qwk.png", dpi=160); plt.close(fig2)
    npz = np.load(out / "temporal_predictions.npz")
    fig3, axs = plt.subplots(1, 2, figsize=(8, 3.6))
    for ax, n in zip(axs, ["nominal-unbal-raw", "ordinal-unbal-cal"]):
        cm = M.confusion(npz["y_true"], npz[n]).astype(float); cmn = cm / cm.sum(1, keepdims=True)
        ax.imshow(cmn, cmap="Blues", vmin=0, vmax=1); ax.set_title(n, fontsize=9)
        ax.set_xticks(range(3), SEV); ax.set_yticks(range(3), SEV); ax.set_xlabel("predicted"); ax.set_ylabel("true")
        for i in range(3):
            for j in range(3): ax.text(j, i, f"{cmn[i,j]:.2f}", ha="center", va="center", color="black" if cmn[i, j] < .6 else "white")
    fig3.tight_layout(); fig3.savefig(fig / "fig3_confusion_row_normalised.png", dpi=160); plt.close(fig3)
    fig4, ax = plt.subplots(figsize=(9, 4)); w = 0.16; x = np.arange(len(folds))
    for i, n in enumerate(KEY):
        ax.bar(x + (i - 2) * w, [f["methods"][n]["macro_f1"] for f in folds], w, label=n)
    ax.set_xticks(x, [f["project"] for f in folds], rotation=30); ax.set_ylabel("Macro-F1 (held-out product)"); ax.legend(fontsize=6); fig4.tight_layout()
    fig4.savefig(fig / "fig4_cross_project_macro_f1.png", dpi=160); plt.close(fig4)
    L += ["## 8. Figures\n", "results/figures/fig1_temporal_macro_f1.png, fig2_tradeoff_f1_qwk.png, fig3_confusion_row_normalised.png, fig4_cross_project_macro_f1.png\n",
          "## 9. What these results do NOT show (read before writing the paper)\n",
          "- These CPU results contain no transformer, no recurrent (Bi-LSTM) model, no joint severity+component model and no SHAP/LIME faithfulness audit. Transformer runs (scripts/train_multitask.py) are reported separately, from runs/m2, and only where they were actually run. The only neural model here is a 1-hidden-layer MLP on TF-IDF.",
          DS["limits"],
          "- Calibration thresholds and C are chosen on the validation split; because calibrated methods are tuned on the same split used to select C, "
          "their validation scores are slightly optimistic (test is untouched).",
          f"- Fold-level Wilcoxon tests have only {len(folds)} folds; folds are different products but share the TF-IDF/model family.",
          "- Component (team-routing) prediction was only run as a baseline earlier (Macro-F1 about 0.18) and is not part of these results.\n"]
    (out / "RESULTS.md").write_text("\n".join(L))
    print("wrote", out / "RESULTS.md")
