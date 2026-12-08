# Transformer on complete BugsRepo (step 7)

Source: Kaggle notebook `meharunshiya/notebook0f7d95074c`, Version 1, committed run.
GPU T4 x2, ran 11,233 s (~3.1 h). Transcribed from the run log; numbers copied verbatim, rounded here to 3–4 dp.

Data: `runs/m1_bugsrepo_bmo` splits (temporal 70/10/20, deduped), test n = 14,321 — the same test rows as the linear results in `SUMMARY_FROM_KAGGLE.md`.
Model: distilroberta-base, 5 epochs, best epoch chosen on validation, 3 seeds (0, 1, 2).

## Test results (mean ± sd over 3 seeds)

| Model | Macro-F1 | QWK | MAE | MCC | Accuracy |
|---|---|---|---|---|---|
| proposed (joint severity + component, CORN ordinal head) | 0.6226 ± 0.0016 | 0.6550 ± 0.0087 | 0.2391 ± 0.0121 | 0.6063 | 0.7733 |
| nominal_sev (joint, nominal severity head) | 0.6276 ± 0.0003 | 0.6696 ± 0.0078 | 0.2235 ± 0.0061 | 0.6256 | 0.7851 |
| single_sev (severity only) | 0.6352 ± 0.0032 | 0.6680 ± 0.0072 | 0.2362 ± 0.0047 | 0.6078 | 0.7734 |
| *Linear: ordinal-unbal-cal (oUc)* | *0.6272* | *0.6613* | *0.2439* | | |
| *Linear: nominal-bal-cal (nbc)* | *0.6244* | *0.6520* | *0.2481* | | |
| *Linear: nominal-unbal-raw (nUr)* | *0.5912* | *0.6669* | *0.2112* | | |

Component prediction (joint models): proposed Macro-F1 0.474, accuracy 0.572; nominal_sev Macro-F1 0.462, accuracy 0.564.

Per-seed severity results (test):
- nominal_sev: F1 0.6280 / 0.6274 / 0.6275; QWK 0.6613 / 0.6766 / 0.6709; MAE 0.2305 / 0.2190 / 0.2211
- proposed: F1 0.6225 / 0.6211 / 0.6242; QWK 0.6647 / 0.6477 / 0.6526; MAE 0.2252 / 0.2474 / 0.2447
- single_sev: F1 0.6361 / 0.6380 / 0.6317; QWK 0.6754 / 0.6675 / 0.6611; MAE 0.2309 / 0.2380 / 0.2398

## Paired bootstrap: calibrated linear (oUc) minus transformer, same 14,321 rows, 2,000 resamples

Positive F1/QWK difference = linear better; positive MAE difference = linear has more error (transformer better).

| Transformer run | ΔMacro-F1 (p) | ΔQWK (p) | ΔMAE (p) |
|---|---|---|---|
| nominal_sev s0 | −0.0008 (0.87) | +0.0000 (0.99) | +0.0134 (<0.001) |
| nominal_sev s1 | −0.0002 (0.95) | −0.0153 (<0.001) | +0.0249 (<0.001) |
| nominal_sev s2 | −0.0003 (0.93) | −0.0096 (0.004) | +0.0228 (<0.001) |
| proposed s0 | +0.0047 (0.28) | −0.0034 (0.37) | +0.0187 (<0.001) |
| proposed s1 | +0.0061 (0.15) | +0.0136 (0.001) | −0.0035 (0.16) |
| proposed s2 | +0.0030 (0.44) | +0.0086 (0.025) | −0.0008 (0.77) |
| single_sev s0 | −0.0089 (0.053) | −0.0142 (<0.001) | +0.0130 (<0.001) |
| single_sev s1 | −0.0108 (0.017) | −0.0062 (0.090) | +0.0059 (0.014) |
| single_sev s2 | −0.0044 (0.27) | +0.0002 (0.95) | +0.0041 (0.071) |

p = 0.0005 is the floor for 2,000 resamples (shown as <0.001).

Against the uncalibrated nominal baseline (nUr), every transformer run is better on Macro-F1 by 0.030–0.047 (all p < 0.001) but worse on MAE (all p < 0.001), mirroring the calibration trade-off seen in the linear models.

Seed counts (Macro-F1, linear oUc minus transformer):
- vs nominal_sev: linear better in 0/3 (all differences < 0.001, a tie)
- vs proposed: linear better in 3/3 (none significant)
- vs single_sev: linear better in 0/3 (1 of 3 significant at 0.05)

## Plain reading

1. On the complete BugsRepo data, the best transformer (severity-only) beats the best linear model by about 0.008 Macro-F1. That gain is significant in only one of three seeds. The joint nominal transformer is level with the linear model on Macro-F1. It is better on MAE in all three seeds and on QWK in two of three.
2. Our "proposed" joint CORN model is the weakest transformer here. It ties the calibrated linear model on Macro-F1 and is worse on QWK in two of three seeds. On MSR2013 the joint model was the best transformer. **That advantage does not carry over to this dataset.**
3. Across both datasets, the transformer gains over a validation-calibrated TF-IDF linear model are at most about 0.01 Macro-F1. That is small next to the roughly 0.07 that a random split adds. The transformer costs about 1 GPU-hour per configuration on a T4 x2, against seconds on a CPU for the linear model.

## Validation curves and undertraining caveat

- **proposed:** validation score was still rising at the last epoch for seeds 0 and 2 (0.5395 → 0.5438 and 0.5453 → 0.5471). It may be slightly undertrained.
- **nominal_sev:** the curve had flattened by epochs 3–4.
- **single_sev:** the curve peaked at epoch 2 and then fell, so it is not undertrained.

The joint models' validation score is a different quantity from single_sev's (about 0.54 vs about 0.65), so these curves can be compared within a model, not across models.

This goes in threats to validity: a fixed 5-epoch budget may slightly understate the proposed model.
