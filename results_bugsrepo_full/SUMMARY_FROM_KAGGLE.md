# Step 8 - BugsRepo descriptions from the comments files (Kaggle notebook7852eca0ec Version 1, CPU, 1,461 s)

## What the comments files contain
- comments_Dataset_Part_1.csv 1,617,552,267 bytes, md5 6857750abcda7faa1dd85f4b75969224 (same md5 as Part 2 on Zenodo -> Part 2 skipped)
- comments_Dataset_Part_3.csv 36,310,793 bytes, md5 5a43cdab717d40989c4466c8f3ef4a3b
- Description rows (count == 0): 62,298; unique bugs 52,243
- Joined with metadata defects (117,804): 19,869 -> after cleaning (severity set, defect, length) 11,788 reports,
  [low, medium, high] = [3,659, 6,114, 2,015]; 2021-03-28 to 2024-11-15; 0 exact duplicates.

**Conclusion: the comments files cover FEWER labelled defects (11,788) than the quality-filtered 100k file (18,983).**
BugsRepo's public release therefore has description text for only about a quarter of the ~72k labelled defects, whichever
file is used. Both text-bearing subsets over-represent high severity relative to all labelled defects
(17-19% high vs about 8%). The 18,983-report set stays the main BugsRepo dataset; this 11,788 set is a second,
independently assembled subset used as a robustness check.

## Temporal split (n = 8,251 / 1,179 / 2,358; test [736, 1,265, 357])
| method | Macro-F1 [95% CI] | QWK | MAE | Acc |
|---|---|---|---|---|
| majority | 0.233 | 0.000 | 0.464 | 0.536 |
| nominal-unbal-raw | 0.573 [0.550, 0.595] | 0.530 | 0.300 | 0.706 |
| nominal-unbal-cal | 0.605 [0.581, 0.626] | 0.541 | 0.325 | 0.687 |
| nominal-bal-cal | 0.613 [0.590, 0.634] | 0.550 | 0.322 | 0.690 |
| ordinal-unbal-cal | 0.617 [0.596, 0.637] | 0.558 | 0.343 | 0.671 |
| ordinal-bal-cal | 0.617 [0.596, 0.639] | 0.564 | 0.319 | 0.689 |
| ridge-bal-cal | 0.597 | 0.548 | 0.339 | 0.668 |
| mlp-raw / mlp-cal | 0.571 / 0.614 | 0.509 / 0.531 | 0.317 / 0.349 | - |

Paired (A-B): ordinal-bal-cal vs nominal-unbal-raw F1 +0.044 (p=0.002); vs nominal-bal-cal F1 +0.004 (p=0.54), QWK +0.014 (p=0.10);
nominal-bal-cal vs nominal-bal-raw F1 +0.012 (p=0.11). ordinal-unbal-cal minus mlp-cal +0.003 (p=0.68).

## Cross-product (8 folds, Wilcoxon)
ordinal-unbal-cal vs nominal-unbal-raw F1 +0.022 (6/8, p=0.055), QWK +0.027 (8/8, p=0.008);
nominal-unbal-cal vs nominal-unbal-raw F1 +0.022 (6/8, p=0.039); ordinal-unbal-cal vs nominal-unbal-cal F1 +0.001 (5/8, p=0.74).
MLP: mlp-cal mean 0.558 vs ordinal-unbal-cal 0.574 (oUc better 7/8, p=0.148).

## Rolling origin (ordinal-unbal-cal vs nominal-unbal-raw Macro-F1)
0.647 vs 0.601; 0.643 vs 0.611; 0.640 vs 0.588; 0.604 vs 0.585 (calibrated ahead in 4/4 windows).

## Random vs temporal split (3 seeds; 0 duplicates)
nominal-unbal-raw 0.617 vs 0.573 (+0.044); nominal-unbal-cal 0.635 vs 0.605; ordinal-unbal-cal 0.646 vs 0.617 (+0.029);
nominal-bal-cal 0.635 vs 0.613.

## Agreement with the 18,983-report BugsRepo set
Same pattern: calibration/class weights give the gains; ordinal vs nominal given calibration is a tie on Macro-F1;
calibrated MLP ties the calibrated linear model; random splits overstate scores by about 0.03-0.05 Macro-F1.
