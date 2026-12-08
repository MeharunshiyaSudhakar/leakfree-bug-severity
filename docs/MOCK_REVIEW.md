# Mock EMSE review (8 Dec 2026) and how each point was handled

| # | Likely reviewer objection | Action taken in the manuscript |
|---|---|---|
| 1 | "Leak-free" only removes exact duplicates; reworded near-duplicates may still leak | Stated in Sect. 3.2 (step 1) and added to Threats (internal validity) |
| 2 | Is the TF-IDF vocabulary fitted on training data only? | Stated explicitly in Sect. 3.2 (step 4); confirmed in code (`fit_transform` on the training split only) |
| 3 | The random-split explanation (shared period/releases) is asserted, not tested | Reworded as a likely explanation that was not tested directly |
| 4 | The MSR 2013 random-vs-temporal comparison mixes leakage with a class-mix change | Added a sentence: Table 4 measures the score a study would report, which combines both |
| 5 | Calibration is tuned for Macro-F1, so gains on Macro-F1 are expected | Stated that the transformers use the same validation calibration, so RQ4 compares equally tuned models |
| 6 | Many tests, no multiplicity control | Added a Holm correction for the RQ4 families (9 runs per dataset and metric) and reported what survives; added Holm (1979) to the references |
| 7 | Only one transformer, no LLMs | Justified by the compute budget, with evidence that a fine-tuned Llama 3 was only slightly above CodeBERT (Kanatov et al. 2026); remains a threat |
| 8 | No effect sizes | Stated that mean differences with 95% intervals are the effect sizes |
| 9 | "Proposed" model wording is confusing in an evaluation paper | Renamed the variant to joint_ord in the text, Table 6 and Fig. 3 |
| 10 | Literature table counts and claims must match the papers | Re-checked Kukkar, Silva De Oliveira, Nice and Gottumukkala against full texts and corrected Table 1 and the pattern counts (7 severity predictors, not 9) |
| 11 | Component result on BugsRepo has no baseline | Stated that no linear component baseline was run on BugsRepo |
| 12 | Claims of releasing splits and predictions | Reworded: the code rebuilds the splits; data, predictions and logs go to Zenodo on acceptance |
| 13 | TF-IDF settings and library versions not reported | Added the TF-IDF settings (Sect. 3.3) and pointed to the repository's requirements file |

## Remaining limitations, stated in the paper and not fixable without new experiments

- No near-duplicate detection.
- 500 bootstrap resamples on BugsRepo.
- One transformer family.
- 3 seeds per variant.
