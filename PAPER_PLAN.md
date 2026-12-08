# Paper plan v2 (EISEJ) - built ONLY on what was actually run (see results/RESULTS.md)

## Working title
**Calibrated Ordinal Linear Models for Bug Severity Prediction Under Temporal and Cross-Project Evaluation**
(if the transformer run succeeds, add: "...with a Lightweight-Transformer Comparison")

## One contribution (state it once, early)
A leak-free evaluation (rolling-time, temporal, leave-one-product-out) showing that
(i) accuracy is misleading (majority-class accuracy 0.815 beats every calibrated model),
(ii) validation-set calibration is the main source of Macro-F1 gain, and
(iii) ordinal (cumulative) decoding gives a smaller QWK gain on top of it, while
(iv) a small neural baseline does not beat the calibrated linear model.

## Claims you CAN make now (each is a number in RESULTS.md)
1. Temporal test: ordinal-unbal-cal Macro-F1 0.544 vs plain nominal 0.513 (paired bootstrap p=0.001).
2. Cross-project (8 products): beats plain baseline on Macro-F1 in 8/8 (mean +0.050, Wilcoxon p=0.008).
3. Rolling time windows (4): beats the plain baseline in 4/4 (+0.065, +0.055, +0.041, +0.037) - the gap SHRINKS as
   training data grows; the QWK advantage vanishes in the last window (-0.005). Say this openly.
4. Calibration, not class weighting, drives the gain (0.544 vs 0.539 with weights; weights on raw ordinal hurt: 0.474).
5. Ordinal vs nominal given calibration: Macro-F1 +0.011 (p=0.078, NOT significant), QWK +0.039 (p=0.023).
6. Calibration trades MAE for Macro-F1 (MAE worse in 7/8 folds).
7. A 1-hidden-layer MLP on TF-IDF (same protocol) is not better: 0.510 raw / 0.506 calibrated vs 0.544 (p=0.002);
   cross-project p=0.023 (raw) and p=0.312 (calibrated; NOT significant).

## Why these claims are still BLOCKED (and what unblocks each)
| Blocked claim | Why | What unblocks it |
|---|---|---|
| "Transformers do/don't help" | no transformer was trained (no GPU in my environment) | Kaggle run of Module 2 on the same splits |
| "Joint severity+component learning helps" | joint model never trained; linear models have no shared representation | same Kaggle run (it has the joint model + single-task ablations) |
| "Explanations are faithful" | for linear models faithfulness is true by construction (attribution = weight x feature), so a test proves nothing; a real study needs a nonlinear model + human raters | transformer + SHAP + 2 raters on >=200 reports with agreement reported (Schulte et al. protocol) |
| "Beats published deep models" | other papers used other data/splits/labels | re-implement their model on YOUR splits (Bi-LSTM+Attention from Adel et al.) |
| "Generalises to descriptions / newer data / other trackers" | one dataset, titles only, 2013 snapshot | a second dataset with description text (run inspect_data.py; Module 1 already supports a description column) |

## What YOU do (in order; ~2-3 weeks of work)
1. [1 hour] Reproduce on your PC: convert_msr2013.py --download, then run_module3.py temporal / lopo / rolling / mlp / report.
   Your numbers must match results/RESULTS.md (the pipeline is deterministic). If not, send me the diff.
2. [1 day] Kaggle GPU: kaggle_module2.ipynb -> smoke run -> proposed model (5 seeds) -> ablations. Send me summary.json files.
   DECISION RULE (decide now, before seeing results): if the transformer beats ordinal-unbal-cal on Macro-F1 with paired p<0.05
   in temporal AND wins >=6/8 cross-project folds, the paper's main method becomes the transformer; otherwise the paper
   reports "calibrated linear models are sufficient on title-only data" (still a valid, honest contribution).
3. [2-3 days] Second dataset with descriptions (strongest single upgrade for EISEJ reviewers). Candidates seen in my
   search (schemas NOT verified by me): BugsRepo (Bugzilla bug reports + comments), a Hugging Face Eclipse Bugzilla
   dataset. Run scripts/inspect_data.py on it, pass --severity-col etc. NOTE Mozilla's current severity uses S1-S4;
   ordtriage does not map it yet - tell me the values you see and I will add a documented mapping.
4. [1-2 days] Optional: Bi-LSTM+Attention baseline (Adel et al.) on your splits - I can write it for you; it needs torch/GPU to run.
5. [1 week] Write the manuscript from RESULTS.md only. Every claim sentence must cite a table/figure number.
6. Before submission: check EISEJ's current author guidelines/template and ask the editor how to address the earlier desk
   rejection ("contribution too limited or not clear") - the single stated contribution above is the answer to that.
7. Release code + splits + leakage reports on Zenodo/GitHub and cite the DOI in the paper (reproducibility is a selling point).

## Honest risk assessment
Effect sizes are modest (+0.03-0.05 Macro-F1) and shrink with more data; novelty is empirical/methodological, not a new model.
Steps 2 and 3 are what move this from "borderline" to "defensible". No outcome is guaranteed.
