# Transformer results, MSR 2013 temporal split (transcribed from Kaggle log, notebookb28aaff926 Version 1, GPU T4 x2)

Version 1 FINISHED successfully in 17,824.9 s (output 558.84 MB); all numbers below are from its final log (2026-12-08 15:07 IST).

Setup: distilroberta-base, max length 64, 5 epochs, patience 2, 3 seeds (0, 1, 2), same temporal split and leakage check
as the linear models (210,116 rows after dedupe; 2,817 duplicates removed; leakage PASS). Each epoch about 325 s.
Note: one seed takes about 29 minutes; the three models take about 4.3 hours in total.

| model | severity Macro-F1 (mean ± sd over 3 seeds) | Accuracy | QWK | MAE | MCC | component Macro-F1 |
|---|---|---|---|---|---|---|
| proposed: joint severity + component, ordinal (CORN), logit adjustment, validation calibration | 0.540 ± 0.009 | 0.778 ± 0.014 | 0.428 ± 0.013 | 0.227 ± 0.014 | 0.391 ± 0.012 | 0.222 ± 0.002 |
| nominal_sev: same, but nominal severity head (--no-ordinal) | 0.538 ± 0.007 | 0.775 ± 0.018 | 0.423 ± 0.014 | 0.230 ± 0.019 | 0.384 ± 0.012 | 0.217 ± 0.008 |
| single_sev: severity only (--tasks severity) | 0.524 ± 0.007 | 0.766 ± 0.010 | 0.399 ± 0.014 | 0.238 ± 0.011 | 0.358 ± 0.012 | - |

Reference (same split, CPU, this Kaggle run): ordinal-unbal-cal Macro-F1 0.5438, QWK 0.4543, MAE 0.1987, Acc 0.8041;
nominal-unbal-raw 0.5125; majority 0.2994 (acc 0.8153). Earlier component baseline (LinearSVC) Macro-F1 about 0.18.

Paired bootstrap tests printed by compare_runs.py (A minus B, seed 0 predictions only, 2,000 resamples, identical test rows):
- proposed (seed 0) vs plain LinearSVC baseline from run_module1 (Macro-F1 0.5117, uncalibrated):
  Macro-F1 +0.0279 [+0.021, +0.035] p=0.0005; QWK +0.0282 [+0.019, +0.038] p=0.0005; MAE better by 0.0092 [0.005, 0.014] p=0.0005.
- proposed (seed 0, ordinal head) vs nominal_sev (seed 0, nominal head):
  Macro-F1 -0.0057 [-0.010, -0.001] p=0.018; QWK -0.0178 [-0.024, -0.011] p=0.0005; MAE worse by 0.0197 [0.017, 0.023] p=0.0005.
  So on seed 0 the ordinal head is significantly WORSE than the nominal head, while the 3-seed means favour it by +0.002:
  the ordinal head has no consistent effect in the transformer.
- NOT yet tested: transformer vs the CALIBRATED linear model (ordinal-unbal-cal, 0.5438). This is the comparison the paper
  needs; it requires joining runs/m2/*/seed*/predictions.csv with results_kaggle/temporal_predictions.npz on report_id.

Reading:
- Transformer severity Macro-F1 (0.540) is about equal to the calibrated linear model (0.544) and lower on QWK (0.428 vs 0.454)
  and MAE (0.227 vs 0.199). It is a tie at best, not a win.
- Ordinal vs nominal head inside the transformer: +0.002 Macro-F1, +0.005 QWK - within seed noise (sd about 0.007-0.009).
- Joint training helps the transformer: severity-only 0.524 vs joint 0.540 (3-seed means, not paired-tested).
- Component (team routing) Macro-F1 0.22 vs about 0.18 for the linear baseline - the only place the transformer adds something.

Kaggle-run CPU numbers on MSR 2013 also confirm the sandbox run to the third decimal for most methods
(e.g. ordinal-unbal-cal 0.5438 here vs 0.544 sandbox).
Checked 2026-12-08: the 0.542 from split_inflation's temporal run on the Kaggle CPU commit is NOT a code difference. In the sandbox,
(a) prepare() via the run_module3 path and via split_inflation's path give identical frames, both scoring 0.5438 (same C=0.03,
same tuned thresholds), and (b) running split_inflation.py itself (random runs first, then temporal) also gives 0.544, with
seed-0 random scores identical to Kaggle's (0.472 / 0.531 / 0.539). So the 0.0018 gap comes from the Kaggle CPU environment
(numerical differences that move the validation-tuned ordinal threshold). Report 0.544 (reproduced in 3 of 4 runs, two
environments) and state in threats to validity that calibrated scores can vary by about 0.002 across environments.

## Paired test: calibrated linear vs every transformer run (all 9 runs, identical 42,023 test rows)
Kaggle notebook `notebooka910f37260` Version 1 ("Paired test: transformer vs calibrated linear", CPU, 112.7 s), script
scripts/paired_vs_linear.py, 2,000 bootstrap resamples, A minus B with A = linear. For MAE a negative value means the linear
model is better. Alignment: results_kaggle/temporal_predictions.npz order == runs/m1_temporal/splits/test.parquet (labels checked);
each transformer predictions.csv re-indexed by report_id and its labels checked.

Per-run test scores (Macro-F1 / QWK / MAE):
- linear ordinal-unbal-cal 0.5438 / 0.4543 / 0.1987; nominal-bal-cal 0.5391 / 0.4401 / 0.2009; nominal-unbal-raw 0.5125 / 0.4626 / 0.1559
- proposed seed0 0.5396 / 0.4207 / 0.2288; seed1 0.5319 / 0.4199 / 0.2403; seed2 0.5495 / 0.4423 / 0.2118
- nominal_sev seed0 0.5453 / 0.4385 / 0.2092; seed1 0.5361 / 0.4182 / 0.2358; seed2 0.5322 / 0.4129 / 0.2455
- single_sev seed0 0.5287 / 0.4025 / 0.2297; seed1 0.5165 / 0.3837 / 0.2506; seed2 0.5270 / 0.4114 / 0.2343

ordinal-unbal-cal minus transformer:
| transformer run | Macro-F1 [95% CI] p | QWK [95% CI] p | MAE [95% CI] p |
|---|---|---|---|
| proposed/seed0 | +0.0042 [-0.0024, +0.0105] p=0.238 | +0.0335 [+0.0251, +0.0417] p<0.001 | -0.0301 [-0.0339, -0.0262] p<0.001 |
| proposed/seed1 | +0.0119 [+0.0051, +0.0181] p=0.001 | +0.0343 [+0.0261, +0.0423] p<0.001 | -0.0416 [-0.0453, -0.0379] p<0.001 |
| proposed/seed2 | -0.0057 [-0.0124, +0.0005] p=0.072 | +0.0119 [+0.0038, +0.0200] p=0.002 | -0.0130 [-0.0166, -0.0094] p<0.001 |
| nominal_sev/seed0 | -0.0016 [-0.0081, +0.0048] p=0.601 | +0.0157 [+0.0072, +0.0241] p<0.001 | -0.0104 [-0.0139, -0.0068] p<0.001 |
| nominal_sev/seed1 | +0.0077 [+0.0007, +0.0143] p=0.029 | +0.0361 [+0.0278, +0.0451] p<0.001 | -0.0371 [-0.0409, -0.0333] p<0.001 |
| nominal_sev/seed2 | +0.0116 [+0.0052, +0.0177] p<0.001 | +0.0413 [+0.0327, +0.0502] p<0.001 | -0.0468 [-0.0506, -0.0430] p<0.001 |
| single_sev/seed0 | +0.0151 [+0.0079, +0.0221] p<0.001 | +0.0518 [+0.0424, +0.0611] p<0.001 | -0.0310 [-0.0348, -0.0270] p<0.001 |
| single_sev/seed1 | +0.0273 [+0.0202, +0.0338] p<0.001 | +0.0706 [+0.0614, +0.0794] p<0.001 | -0.0519 [-0.0557, -0.0475] p<0.001 |
| single_sev/seed2 | +0.0168 [+0.0102, +0.0232] p<0.001 | +0.0429 [+0.0343, +0.0517] p<0.001 | -0.0355 [-0.0395, -0.0316] p<0.001 |
(p printed as 0.0005 = floor at 2,000 resamples; shown as p<0.001.)

nominal-unbal-raw (plain, uncalibrated) minus transformer: Macro-F1 lower than every run (-0.016 to -0.037, p<0.001) except
single_sev/seed1 (-0.004, p=0.28); but QWK higher (+0.020 to +0.079) and MAE lower (-0.053 to -0.095) in all 9 runs,
because the uncalibrated model predicts the dominant 'medium' class more often (ordinal metrics reward that).

Verdict (this is what the paper can state):
- No transformer run is significantly better than the calibrated linear model on any metric.
- The calibrated linear model is significantly better on QWK and MAE in 9/9 runs.
- Macro-F1: tie with the two joint models (linear significantly better in 3/6 runs, transformer never significantly better,
  one run p=0.072 in the transformer's favour); linear significantly better than the severity-only transformer in 3/3 runs.
- Against an uncalibrated baseline the transformer looks clearly better on Macro-F1 - the "weak baseline" effect.
