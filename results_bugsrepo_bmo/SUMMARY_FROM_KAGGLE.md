# Complete BugsRepo dataset (descriptions fetched from bugzilla.mozilla.org) - Kaggle notebooke4c3905418 Version 1

Run "Step 8b: complete BugsRepo via Bugzilla API", CPU, 4,354 s, output 467.94 MB (includes data/bmo_descriptions.csv,
data/bugsrepo_bmo.csv, results_bugsrepo_bmo/, runs/m1_bugsrepo_bmo/splits, ordtriage_bmo_results.zip). Numbers copied
from the run log; canonical values are the JSON files in that output.

## Data
- Labelled defects in BugsRepo metadata (type defect, severity S1-S4 or legacy name): 71,879
- Descriptions (comment 0) fetched from the public Bugzilla REST API (Dec 2026): 71,781 (99.86%); 98 missing
  (most likely bugs that are now private or deleted). Fetch took 1,815 s.
- After cleaning: 71,607 reports (3 too short, 171 exact duplicates removed); [low, medium, high] = [38,249, 27,862, 5,496]
  (53.4% / 38.9% / 7.7%); 2021-01-27 to 2024-11-15; description median 1,248 characters, 3.4% empty.
- This is the full triaged population, not a selected subset: the class mix matches all labelled defects
  (the 18,983 and 11,788 text subsets had 17-19% high).
- Temporal split 50,125 / 7,161 / 14,321; test [6,861, 6,412, 1,048]; leakage check PASS.
- Products (top 8 = LOPO folds): Core 38,496; Firefox 9,237; Toolkit 3,776; DevTools 3,450; Fenix 3,435; Testing 2,813;
  Thunderbird 2,282; Web Compatibility 1,449.

## Temporal split (test n = 14,321; bootstrap 500)
| method | Macro-F1 [95% CI] | QWK [95% CI] | MAE | Acc | MCC |
|---|---|---|---|---|---|
| majority | 0.216 | 0.000 | 0.594 | 0.479 | 0.000 |
| nominal-unbal-raw | 0.591 [0.582, 0.600] | 0.667 [0.658, 0.678] | 0.211 | 0.794 | 0.633 |
| nominal-unbal-cal | 0.622 [0.613, 0.632] | 0.640 [0.630, 0.653] | 0.256 | 0.761 | 0.587 |
| nominal-bal-raw | 0.619 [0.609, 0.628] | 0.667 | 0.225 | 0.783 | 0.619 |
| nominal-bal-cal | 0.624 [0.615, 0.633] | 0.652 | 0.248 | 0.764 | 0.593 |
| ordinal-unbal-raw | 0.584 [0.575, 0.593] | 0.677 | 0.205 | 0.798 | 0.643 |
| ordinal-unbal-cal | 0.627 [0.618, 0.637] | 0.661 [0.652, 0.672] | 0.244 | 0.766 | 0.596 |
| ordinal-bal-raw | 0.625 | 0.649 | 0.264 | 0.752 | 0.578 |
| ordinal-bal-cal | 0.620 [0.610, 0.629] | 0.669 [0.660, 0.679] | 0.231 | 0.777 | 0.611 |
| ridge-bal-cal | 0.616 | 0.651 | 0.253 | 0.757 | 0.579 |
| mlp-raw | 0.592 [0.584, 0.602] | 0.651 | 0.221 | - | - |
| mlp-cal | 0.624 [0.615, 0.633] | 0.665 | 0.230 | 0.780 (from Kaggle output mlp/temporal.json) | - |

Note the metric trade-off on this dataset: uncalibrated models have the best QWK/MAE/accuracy (they predict the two big
classes well) but the worst Macro-F1 (they rarely predict "high"); calibration raises Macro-F1 by ~0.03-0.04 at a cost in
MAE. Accuracy (0.79-0.80) ranks the methods almost in reverse of Macro-F1.

### Paired bootstrap (A minus B)
| A vs B | Macro-F1 | QWK | MAE |
|---|---|---|---|
| ordinal-bal-cal vs nominal-unbal-raw | +0.0287 [+0.020, +0.037] p=0.002 | +0.0017 p=0.636 | +0.0196 p=0.002 |
| ordinal-bal-cal vs nominal-bal-raw | +0.0008 p=0.868 | +0.0012 p=0.684 | +0.0057 p=0.002 |
| ordinal-bal-cal vs nominal-bal-cal | -0.0045 p=0.260 | +0.0166 [+0.010, +0.023] p=0.002 | -0.0173 p=0.002 |
| ordinal-bal-raw vs nominal-bal-raw | +0.0062 p=0.128 | -0.0186 p=0.002 | +0.0385 p=0.002 |
| nominal-bal-cal vs nominal-bal-raw | +0.0053 p=0.136 | -0.0154 p=0.002 | +0.0230 p=0.002 |
| ordinal-bal-cal vs ordinal-unbal-cal | -0.0073 p=0.044 | +0.0073 p=0.008 | -0.0131 p=0.002 |
| ordinal-bal-cal vs ridge-bal-cal | +0.0036 p=0.324 | +0.0180 p=0.002 | -0.0221 p=0.002 |
MLP: ordinal-unbal-cal minus mlp-raw +0.0348 (p=0.002); minus mlp-cal +0.0033 (p=0.412).

## Cross-product (8 folds, Wilcoxon)
- ordinal-unbal-cal vs nominal-unbal-raw: F1 +0.017 (7/8, p=0.078); QWK -0.009 (2/8, p=0.195); MAE +0.058 (0/8, p=0.008)
- nominal-unbal-cal vs nominal-unbal-raw: F1 +0.014 (6/8, p=0.148); QWK -0.028 (1/8, p=0.039); MAE +0.066 (0/8, p=0.008)
- ordinal-unbal-cal vs nominal-unbal-cal: F1 +0.003 (5/8, p=0.641); QWK +0.019 (7/8, p=0.039)
- ordinal-bal-cal vs nominal-bal-cal: F1 -0.001 (4/8, p=0.945); QWK +0.023 (8/8, p=0.008)
- Per fold oUc / nUr / nUc: Core 0.660/0.652/0.626; DevTools 0.675/0.698/0.690; Fenix 0.462/0.459/0.492; Firefox 0.575/0.526/0.565;
  Testing 0.648/0.591/0.634; Thunderbird 0.564/0.557/0.560; Toolkit 0.610/0.578/0.605; Web Compatibility 0.299/0.298/0.300
- MLP cross-product: mlp-raw mean 0.560, mlp-cal 0.553 vs oUc 0.562 (oUc better 5/8 p=0.641; 6/8 p=0.250)

## Rolling origin (Macro-F1 / QWK)
| train share | window | nUr | nUc | oUc | nbc | obc |
|---|---|---|---|---|---|---|
| 0.40 | 2022-09..2023-02 | 0.617/0.636 | 0.624/0.596 | 0.638/0.620 | 0.623/0.588 | 0.642/0.637 |
| 0.55 | 2023-03..2023-09 | 0.630/0.685 | 0.664/0.668 | 0.668/0.693 | 0.670/0.672 | 0.663/0.693 |
| 0.68 | 2023-09..2024-03 | 0.611/0.661 | 0.640/0.640 | 0.644/0.654 | 0.639/0.653 | 0.641/0.663 |
| 0.80 | 2024-03..2024-11 | 0.591/0.686 | 0.633/0.661 | 0.627/0.687 | 0.631/0.682 | 0.621/0.682 |

## Random vs temporal split (3 seeds; 0.2-0.3% of random test texts also in train)
| method | random, dup kept | random, dedup | temporal | inflation (random dedup - temporal) |
|---|---|---|---|---|
| majority | 0.232 | 0.232 | 0.216 | - |
| nominal-unbal-raw | 0.668 [0.666, 0.671] | 0.665 | 0.591 | +0.074 |
| nominal-unbal-cal | 0.694 | 0.690 | 0.622 | +0.068 |
| ordinal-unbal-cal | 0.698 [0.697, 0.701] | 0.695 | 0.627 | +0.068 |
| nominal-bal-cal | 0.695 | 0.691 | 0.624 | +0.067 |
Random splits overstate Macro-F1 by about 0.07 on the complete data (vs ~0.03-0.05 on the subsets, none on MSR 2013).

## Consistency with the subsets
18,983 subset: oUc 0.633, nUr 0.595, random inflation ~+0.03-0.05. 11,788 subset: oUc 0.617, nUr 0.573, inflation ~+0.03-0.04.
Complete: oUc 0.627, nUr 0.591, inflation ~+0.07. Calibration gain and the ordinal~nominal tie (given calibration) hold in all three.
