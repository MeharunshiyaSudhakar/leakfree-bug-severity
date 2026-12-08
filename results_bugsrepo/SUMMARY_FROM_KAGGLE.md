# BugsRepo + split-inflation results (transcribed from Kaggle notebook output, 2026-12-08)

Source: Kaggle draft notebook `notebook2b8806e582`, output of `scripts/summarize_results.py results_bugsrepo results_msr2013`.
The canonical numbers are the JSON files written on Kaggle (`results_bugsrepo/`, `results_msr2013/`); this file is a
hand transcription from screenshots. VERIFIED 2026-12-08: a clean re-run committed as Kaggle notebook `notebook6bfc995d4c`
Version 1 ("CPU results: BugsRepo + split inflation", 751 s, CPU) printed identical numbers in its log; its output holds
`ordtriage_cpu_results.zip` (all JSON, reports and code).
Bootstrap: 500 resamples (p-values therefore have a floor of about 0.002).

## BugsRepo (Mozilla Bugzilla 2021-2024, title + description), temporal split
n train/val/test = 13,288 / 1,898 / 3,797; test classes [low, medium, high] = [1136, 2081, 580]

| method | Macro-F1 [95% CI] | QWK [95% CI] | MAE | Acc | MCC |
|---|---|---|---|---|---|
| majority | 0.236 [0.231, 0.241] | 0.000 | 0.452 | 0.548 | 0.000 |
| nominal-unbal-raw | 0.595 [0.577, 0.611] | 0.534 [0.509, 0.557] | 0.305 | 0.706 | 0.473 |
| nominal-unbal-cal | 0.629 [0.612, 0.645] | 0.551 [0.521, 0.576] | 0.332 | 0.687 | 0.462 |
| nominal-bal-raw | 0.611 [0.595, 0.627] | 0.543 [0.519, 0.564] | 0.326 | 0.689 | 0.451 |
| nominal-bal-cal | 0.632 [0.616, 0.649] | 0.555 [0.528, 0.580] | 0.332 | 0.688 | 0.465 |
| ordinal-unbal-raw | 0.584 [0.567, 0.600] | 0.549 [0.528, 0.570] | 0.289 | 0.715 | 0.491 |
| ordinal-unbal-cal | 0.633 [0.616, 0.649] | 0.570 [0.546, 0.592] | 0.321 | 0.692 | 0.466 |
| ordinal-bal-raw | 0.614 [0.597, 0.630] | 0.543 [0.519, 0.567] | 0.363 | 0.659 | 0.429 |
| ordinal-bal-cal | 0.626 [0.610, 0.643] | 0.565 [0.542, 0.586] | 0.315 | 0.696 | 0.467 |
| ridge-bal-cal | 0.602 [0.586, 0.618] | 0.540 [0.515, 0.563] | 0.357 | 0.658 | 0.414 |

### Paired bootstrap (A minus B; MAE negative = A better)
| A vs B | Macro-F1 | QWK | MAE |
|---|---|---|---|
| ordinal-bal-cal vs nominal-unbal-raw | +0.0315 [+0.019, +0.044] p=0.002 | +0.0302 [+0.012, +0.049] p=0.002 | +0.0100 [+0.000, +0.020] p=0.060 |
| ordinal-bal-cal vs nominal-bal-raw | +0.0151 [+0.003, +0.027] p=0.008 | +0.0219 [+0.006, +0.036] p=0.004 | -0.0108 [-0.020, -0.000] p=0.052 |
| ordinal-bal-cal vs nominal-bal-cal | -0.0063 [-0.017, +0.005] p=0.260 | +0.0092 [-0.006, +0.024] p=0.248 | -0.0169 [-0.027, -0.006] p=0.002 |
| ordinal-bal-raw vs nominal-bal-raw | +0.0028 [-0.009, +0.013] p=0.640 | +0.0001 [-0.015, +0.014] p=0.972 | +0.0371 [+0.027, +0.048] p=0.002 |
| nominal-bal-cal vs nominal-bal-raw | +0.0215 [+0.009, +0.032] p=0.002 | +0.0127 [-0.007, +0.032] p=0.224 | +0.0061 [-0.005, +0.018] p=0.328 |
| ordinal-bal-cal vs ordinal-unbal-cal | -0.0069 [-0.014, +0.000] p=0.064 | -0.0055 [-0.013, +0.003] p=0.184 | -0.0066 [-0.012, -0.001] p=0.028 |
| ordinal-bal-cal vs ridge-bal-cal | +0.0240 [+0.012, +0.037] p=0.002 | +0.0251 [+0.007, +0.041] p=0.004 | -0.0421 [-0.053, -0.031] p=0.002 |

### Cross-product (leave-one-product-out, 8 folds; Wilcoxon over folds)
| A vs B | Macro-F1 | QWK | MAE |
|---|---|---|---|
| ordinal-unbal-cal vs nominal-unbal-raw | +0.004, A better 6/8, p=0.547 | -0.002, 4/8, p=0.945 | +0.042, A better 0/8, p=0.008 |
| nominal-unbal-cal vs nominal-unbal-raw | +0.022, 7/8, p=0.023 | +0.007, 5/8, p=0.461 | +0.022, 1/8, p=0.016 |
| ordinal-unbal-cal vs nominal-unbal-cal | -0.018, 3/8, p=0.312 | -0.009, 4/8, p=0.547 | +0.020, 2/8, p=0.078 |
| ordinal-bal-cal vs nominal-bal-cal | -0.016, 2/8, p=0.148 | +0.001, 5/8, p=0.844 | +0.012, 3/8, p=0.148 |
| ordinal-unbal-raw vs nominal-unbal-raw | -0.003, 4/8, p=0.742 | +0.013, 5/8, p=0.195 | -0.016, 8/8, p=0.008 |

Per fold Macro-F1 (ordinal-unbal-cal / nominal-unbal-raw / nominal-unbal-cal):
Core (n=9387) 0.613 / 0.612 / 0.623; DevTools (775) 0.681 / 0.716 / 0.708; Fenix (809) 0.409 / 0.406 / 0.458;
Firefox Build System (405) 0.552 / 0.594 / 0.626; Firefox (3273) 0.517 / 0.472 / 0.506; Testing (687) 0.601 / 0.576 / 0.594;
Thunderbird (931) 0.625 / 0.593 / 0.623; Toolkit (1047) 0.557 / 0.555 / 0.559.

### Rolling origin (Macro-F1 / QWK)
| train share | test window | nominal-unbal-raw | nominal-unbal-cal | ordinal-unbal-cal | nominal-bal-cal | ordinal-bal-cal |
|---|---|---|---|---|---|---|
| 0.40 | 2022-10..2023-03 | 0.589/0.501 | 0.603/0.497 | 0.600/0.493 | 0.607/0.505 | 0.601/0.497 |
| 0.55 | 2023-03..2023-08 | 0.635/0.568 | 0.650/0.564 | 0.652/0.584 | 0.647/0.572 | 0.652/0.587 |
| 0.68 | 2023-09..2024-02 | 0.600/0.527 | 0.656/0.579 | 0.646/0.586 | 0.653/0.582 | 0.640/0.584 |
| 0.80 | 2024-02..2024-11 | 0.597/0.547 | 0.611/0.550 | 0.614/0.554 | 0.618/0.557 | 0.619/0.566 |

### MLP (1 hidden layer, 64 units, TF-IDF)
- Temporal: mlp-raw F1 0.584 [0.568, 0.601], QWK 0.518, MAE 0.314; ordinal-unbal-cal minus mlp-raw +0.0486 (p=0.002).
- Temporal: mlp-cal F1 0.625 [0.609, 0.642], QWK 0.551, MAE 0.326; ordinal-unbal-cal minus mlp-cal +0.0081 (p=0.168).
- Cross-product: mlp-raw mean 0.567 vs ordinal-unbal-cal 0.569 (oUc better 4/8, p=0.945); mlp-cal mean 0.575 vs 0.569 (oUc better 3/8, p=0.641).

## Split inflation (same models; random split = stratified 70/10/20, 3 seeds; Macro-F1 mean [min, max], accuracy mean)

### BugsRepo (18,985 rows with duplicates, 18,983 after dedupe; 0% of random-split test texts also in train)
| method | random, duplicates kept | random, deduplicated | temporal |
|---|---|---|---|
| majority | 0.222 (acc 0.498) | 0.222 (0.498) | 0.236 (0.548) |
| nominal-unbal-raw | 0.649 [0.639, 0.659] (0.714) | 0.645 [0.633, 0.657] (0.711) | 0.595 (0.706) |
| nominal-unbal-cal | 0.666 [0.658, 0.675] (0.709) | 0.660 [0.653, 0.665] (0.705) | 0.629 (0.687) |
| ordinal-unbal-cal | 0.662 [0.656, 0.668] (0.707) | 0.663 [0.655, 0.672] (0.703) | 0.633 (0.692) |
| nominal-bal-cal | 0.662 [0.655, 0.669] (0.710) | 0.658 [0.654, 0.667] (0.701) | 0.632 (0.688) |

### MSR 2013 (212,933 rows with duplicates, 210,116 after dedupe; about 1.7% of random-split test titles also in train)
| method | random, duplicates kept | random, deduplicated | temporal |
|---|---|---|---|
| majority | 0.279 (acc 0.721) | 0.280 (0.722) | 0.299 (0.815) |
| nominal-unbal-raw | 0.472 [0.470, 0.473] (0.769) | 0.470 [0.469, 0.472] (0.768) | 0.513 (0.845) |
| nominal-unbal-cal | 0.531 [0.527, 0.535] (0.718) | 0.530 [0.522, 0.534] (0.721) | 0.537 (0.796) |
| ordinal-unbal-cal | 0.539 [0.539, 0.540] (0.725) | 0.541 [0.539, 0.543] (0.722) | 0.542 (0.796) |
| nominal-bal-cal | 0.534 [0.533, 0.536] (0.714) | 0.535 [0.529, 0.539] (0.713) | 0.539 (0.804) |

Duplicate-title subset (random, duplicates kept, ordinal-unbal-cal): seen-in-train F1 0.596 / 0.638 / 0.629 vs unseen 0.538 / 0.538 / 0.537 (seeds 0/1/2).

Note: on Kaggle the MSR 2013 temporal ordinal-unbal-cal Macro-F1 is 0.542, versus 0.544 in the earlier sandbox run
(same code and split; most likely a library-version difference). Report the Kaggle value and state the environment.
