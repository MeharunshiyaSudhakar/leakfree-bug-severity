# Results (auto-generated; every number below comes from results/*.json)

Task: 3-level ordinal bug-severity prediction (low < medium < high) from report **titles**, MSR 2013 Eclipse+Mozilla dataset (Lamkanfi et al.). Models: TF-IDF (word 1-2 grams) + linear SVMs. **No transformer / multi-task model was run for these results.**

## 1. Data and leakage control

- Reports in: 214,908; after cleaning and exact-duplicate removal: 210,116 (2,817 duplicates, 1,975 too short).
- Severity classes overall: {'low': 15246, 'medium': 151800, 'high': 43070}.
- Temporal split (oldest to newest): train 147,081 / val 21,012 / test 42,023; leakage check: **PASS** (0 shared texts; train ends 2010-07-01, test starts 2011-02-16).
- Test class counts [low, medium, high]: [1461, 34260, 6302] (majority share 0.815).
- Cross-project: leave-one-product-out over 8 products, each with a passing leakage check.

## 2. Temporal split: all methods (test set, bootstrap CIs, 1000 resamples)

| method | Macro-F1 [95% CI] | QWK [95% CI] | MAE [95% CI] | MCC | Accuracy | C |
|---|---|---|---|---|---|---|
| majority | 0.299 [0.299, 0.300] | 0.000 [0.000, 0.000] | 0.185 [0.181, 0.188] | 0.000 | 0.815 | - |
| nominal-unbal-raw | 0.513 [0.507, 0.519] | 0.463 [0.451, 0.474] | 0.156 [0.152, 0.159] | 0.449 | 0.845 | 0.3 |
| nominal-unbal-cal | 0.537 [0.530, 0.543] | 0.423 [0.412, 0.434] | 0.211 [0.206, 0.215] | 0.408 | 0.796 | 0.03 |
| nominal-bal-raw | 0.532 [0.525, 0.539] | 0.437 [0.427, 0.447] | 0.205 [0.201, 0.209] | 0.412 | 0.799 | 0.1 |
| nominal-bal-cal | 0.539 [0.532, 0.545] | 0.440 [0.429, 0.450] | 0.201 [0.197, 0.205] | 0.415 | 0.804 | 0.03 |
| ordinal-unbal-raw | 0.513 [0.507, 0.520] | 0.467 [0.456, 0.477] | 0.151 [0.147, 0.154] | 0.455 | 0.850 | 0.3 |
| ordinal-unbal-cal | 0.544 [0.537, 0.550] | 0.454 [0.445, 0.464] | 0.199 [0.195, 0.203] | 0.419 | 0.804 | 0.03 |
| ordinal-bal-raw | 0.474 [0.469, 0.479] | 0.343 [0.334, 0.351] | 0.358 [0.353, 0.363] | 0.312 | 0.652 | 0.3 |
| ordinal-bal-cal | 0.539 [0.533, 0.546] | 0.444 [0.434, 0.453] | 0.204 [0.200, 0.208] | 0.404 | 0.799 | 0.03 |
| ridge-bal-cal | 0.496 [0.490, 0.501] | 0.368 [0.358, 0.377] | 0.264 [0.260, 0.268] | 0.304 | 0.740 | - |

Best Macro-F1: **ordinal-unbal-cal** (0.544); best QWK: **ordinal-unbal-raw** (0.467); best MAE: **ordinal-unbal-raw** (0.151). Majority-class accuracy is 0.815, higher than every calibrated model's accuracy (e.g. 0.804) while its Macro-F1 is 0.299: **accuracy is not a valid headline metric for this task.**

## 3. Ablation grid (kind x class weights x validation calibration)

| model | raw (F1 / QWK / MAE) | calibrated (F1 / QWK / MAE) |
|---|---|---|
| nominal, class weights off | 0.513 / 0.463 / 0.156 | 0.537 / 0.423 / 0.211 |
| nominal, class weights on | 0.532 / 0.437 / 0.205 | 0.539 / 0.440 / 0.201 |
| ordinal, class weights off | 0.513 / 0.467 / 0.151 | 0.544 / 0.454 / 0.199 |
| ordinal, class weights on | 0.474 / 0.343 / 0.358 | 0.539 / 0.444 / 0.204 |

## 4. Paired bootstrap tests on identical test rows (A minus B; for MAE negative = A better)

| comparison (A vs B) | macro_f1 diff [95% CI] (p) | qwk diff [95% CI] (p) | mae diff [95% CI] (p) |
|---|---|---|---|
| ordinal-bal-cal vs nominal-unbal-raw | +0.0269 [+0.0204, +0.0334] (p=0.001) | -0.0191 [-0.0270, -0.0108] (p=0.001) | +0.0483 [+0.0455, +0.0513] (p=0.001) |
| ordinal-bal-cal vs nominal-bal-raw | +0.0071 [+0.0027, +0.0116] (p=0.001) | +0.0065 [+0.0007, +0.0120] (p=0.028) | -0.0005 [-0.0029, +0.0020] (p=0.644) |
| ordinal-bal-cal vs nominal-bal-cal | +0.0003 [-0.0034, +0.0042] (p=0.870) | +0.0035 [-0.0015, +0.0080] (p=0.172) | +0.0033 [+0.0013, +0.0054] (p=0.002) |
| ordinal-bal-raw vs nominal-bal-raw | -0.0580 [-0.0634, -0.0524] (p=0.001) | -0.0944 [-0.1018, -0.0874] (p=0.001) | +0.1537 [+0.1495, +0.1577] (p=0.001) |
| nominal-bal-cal vs nominal-bal-raw | +0.0068 [+0.0029, +0.0106] (p=0.001) | +0.0031 [-0.0019, +0.0086] (p=0.228) | -0.0038 [-0.0059, -0.0017] (p=0.001) |
| ordinal-bal-cal vs ordinal-unbal-cal | -0.0043 [-0.0079, -0.0010] (p=0.004) | -0.0107 [-0.0149, -0.0068] (p=0.001) | +0.0054 [+0.0037, +0.0073] (p=0.001) |
| ordinal-bal-cal vs ridge-bal-cal | +0.0438 [+0.0378, +0.0491] (p=0.001) | +0.0755 [+0.0677, +0.0832] (p=0.001) | -0.0600 [-0.0640, -0.0563] (p=0.001) |

## 5. Per-class recall (temporal test)

| method | recall low | recall medium | recall high |
|---|---|---|---|
| nominal-unbal-raw | 0.025 | 0.934 | 0.554 |
| nominal-bal-cal | 0.174 | 0.863 | 0.627 |
| ordinal-unbal-cal | 0.181 | 0.860 | 0.643 |
| ordinal-bal-cal | 0.194 | 0.858 | 0.617 |
| ridge-bal-cal | 0.240 | 0.795 | 0.553 |
| majority | 0.000 | 1.000 | 0.000 |

## 6. Cross-project (leave-one-product-out, 8 folds): Macro-F1

| held-out product | n_test | high share | nominal-unbal-raw | nominal-bal-cal | ordinal-unbal-cal | ordinal-bal-cal | ridge-bal-cal |
|---|---|---|---|---|---|---|---|
| Bugzilla | 4,471 | 0.21 | 0.256 | 0.317 | 0.335 | 0.334 | 0.337 |
| CDT | 5,509 | 0.13 | 0.395 | 0.403 | 0.418 | 0.416 | 0.413 |
| Core | 73,302 | 0.20 | 0.482 | 0.495 | 0.512 | 0.489 | 0.464 |
| Firefox | 67,687 | 0.23 | 0.413 | 0.449 | 0.440 | 0.462 | 0.425 |
| JDT | 10,565 | 0.13 | 0.305 | 0.380 | 0.389 | 0.393 | 0.395 |
| PDE | 5,539 | 0.11 | 0.323 | 0.370 | 0.377 | 0.378 | 0.395 |
| Platform | 24,151 | 0.17 | 0.363 | 0.422 | 0.416 | 0.420 | 0.407 |
| Thunderbird | 18,892 | 0.26 | 0.397 | 0.443 | 0.445 | 0.455 | 0.422 |
| **mean** |  |  | 0.367 | 0.410 | 0.416 | 0.418 | 0.407 |

### Fold-level tests (n=8 folds; with 8 folds the smallest attainable two-sided Wilcoxon p is 0.0078)

| A vs B | Macro-F1 | QWK | MAE |
|---|---|---|---|
| ordinal-unbal-cal vs nominal-unbal-raw | mean diff +0.050; A better in 8/8; Wilcoxon p=0.008 | mean diff +0.060; A better in 8/8; Wilcoxon p=0.008 | mean diff +0.023; A better in 1/8; Wilcoxon p=0.016 |
| ordinal-bal-cal vs nominal-unbal-raw | mean diff +0.052; A better in 8/8; Wilcoxon p=0.008 | mean diff +0.065; A better in 7/8; Wilcoxon p=0.016 | mean diff +0.030; A better in 1/8; Wilcoxon p=0.016 |
| nominal-unbal-cal vs nominal-unbal-raw | mean diff +0.039; A better in 8/8; Wilcoxon p=0.008 | mean diff +0.022; A better in 5/8; Wilcoxon p=0.195 | mean diff +0.025; A better in 1/8; Wilcoxon p=0.016 |
| ordinal-unbal-cal vs nominal-unbal-cal | mean diff +0.011; A better in 6/8; Wilcoxon p=0.078 | mean diff +0.039; A better in 7/8; Wilcoxon p=0.023 | mean diff -0.002; A better in 3/8; Wilcoxon p=0.844 |
| ordinal-unbal-raw vs nominal-unbal-raw | mean diff -0.002; A better in 1/8; Wilcoxon p=0.195 | mean diff -0.003; A better in 1/8; Wilcoxon p=0.195 | mean diff -0.002; A better in 5/8; Wilcoxon p=0.250 |

## 6b. Rolling-origin temporal robustness (train on the oldest share, test on the next window)

| train share | test window | n_test | nominal-unbal-raw | nominal-bal-cal | ordinal-unbal-cal | diff F1 (ordinal-unbal-cal - nominal-unbal-raw) | diff QWK |
|---|---|---|---|---|---|---|---|
| 0.40 | 2009-01 to 2009-10 | 25,214 | 0.454 | 0.516 | 0.519 | +0.065 | +0.051 |
| 0.55 | 2010-01 to 2010-10 | 25,214 | 0.471 | 0.521 | 0.525 | +0.055 | +0.036 |
| 0.68 | 2010-10 to 2011-11 | 25,214 | 0.493 | 0.534 | 0.534 | +0.041 | +0.011 |
| 0.80 | 2011-11 to 2013-01 | 25,214 | 0.522 | 0.553 | 0.559 | +0.037 | -0.005 |

ordinal-unbal-cal has higher Macro-F1 than nominal-unbal-raw in 4/4 windows (4 windows: descriptive, not a significance test).

## 6c. Neural baseline (feed-forward MLP, 1 hidden layer of 64 units, on 30k TF-IDF features; same splits and calibration protocol)

**This is NOT a recurrent or transformer model** and must not be described as a reproduction of published deep models.

| method | Macro-F1 [95% CI] | QWK [95% CI] | MAE [95% CI] | paired F1 diff of ordinal-unbal-cal minus this |
|---|---|---|---|---|
| mlp-raw | 0.510 [0.503, 0.517] | 0.405 [0.394, 0.416] | 0.199 [0.195, 0.203] | +0.0334 (p=0.002) |
| mlp-cal | 0.506 [0.500, 0.511] | 0.374 [0.365, 0.384] | 0.251 [0.246, 0.255] | +0.0379 (p=0.002) |

- Cross-project (8 folds), mlp-raw: mean Macro-F1 0.395 vs ordinal-unbal-cal 0.416; ordinal-unbal-cal higher in 7/8 folds, Wilcoxon p=0.023.
- Cross-project (8 folds), mlp-cal: mean Macro-F1 0.408 vs ordinal-unbal-cal 0.416; ordinal-unbal-cal higher in 6/8 folds, Wilcoxon p=0.312.

## 7. Global explanation: most influential title n-grams (balanced linear SVMs)

- **y>low (medium-or-high vs low)**: toward higher: crashes, crash, regression, hang, 0800, gcc warning, treeviewer, in yahoo, compile error, wrong page | toward lower: for site, availability, by spellchecker, mailto protocol, of expression, dnd feedback, svg test, mnemonic, search and, uselessly
- **y>medium (high vs rest)**: toward higher: crash, crashes, assertion failure, tvt3, hang, tvt33, hangs, called as, hanging, large workspace | toward lower: should, addon not, start page, borders, closed project, memory view, ipdl, and run, pt, uninitialized value

## 8. Figures

results/figures/fig1_temporal_macro_f1.png, fig2_tradeoff_f1_qwk.png, fig3_confusion_row_normalised.png, fig4_cross_project_macro_f1.png

## 9. What these results do NOT show (read before writing the paper)

- These CPU results contain no transformer, no recurrent (Bi-LSTM) model, no joint severity+component model and no SHAP/LIME faithfulness audit. Transformer runs (scripts/train_multitask.py) are reported separately, from runs/m2, and only where they were actually run. The only neural model here is a 1-hidden-layer MLP on TF-IDF.
- Titles only (no description text); the dataset snapshot ends in 2013; labels are final post-triage values.
- Calibration thresholds and C are chosen on the validation split; because calibrated methods are tuned on the same split used to select C, their validation scores are slightly optimistic (test is untouched).
- Fold-level Wilcoxon tests have only 8 folds; folds are different products but share the TF-IDF/model family.
- Component (team-routing) prediction was only run as a baseline earlier (Macro-F1 about 0.18) and is not part of these results.
