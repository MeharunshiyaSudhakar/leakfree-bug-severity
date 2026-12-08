# How published bug-severity studies evaluate their models (step 9, draft 1, 2026-12-08)

Purpose: give the paper an evidence base for its motivation ("common evaluation choices can mislead"), by recording, for
each study, how the test set was formed and how results were reported. This is a targeted review, not a systematic
literature review: studies were chosen from the four PDFs the author supplied, two surveys, and web searches for
recent severity-prediction work. For several rows only the abstract or part of the paper could be read; those cells say
"not stated in the part read". Every row must be re-checked against the full paper before the manuscript cites it.

## Study-level table

| # | Study (venue, year) | Data | Test-set formation | Duplicates handled? | Headline metric(s) | Significance test? | Notes relevant to our paper |
|---|---|---|---|---|---|---|---|
| 1 | Lamkanfi et al., MSR 2010 | Mozilla, Eclipse, GNOME (9 components), report summaries | Random ~70/30, classes balanced by sampling | Not stated | Per-class precision/recall, ROC AUC | None reported | Binary severe/non-severe; "normal" dropped as unreliable |
| 2 | Tian, Ali, Lo, Hassan, Empirical Software Engineering, 2015 (DOI 10.1007/s10664-015-9409-1) | Eclipse, Mozilla, OpenOffice duplicate buckets | n/a (label-quality study) | Studies duplicates directly | Krippendorff's alpha | n/a | Up to 51% of duplicate buckets carry inconsistent severity labels (Eclipse 50.8%, Mozilla 36.6% of reports); recommends agreement measures over precision/recall because severity is ordinal and imbalanced |
| 3 | Kukkar et al., Sensors, 2019 | 5 small sets (539-795 reports each: Mozilla, Eclipse, JBoss, OpenFOAM, Firefox) | 10-fold cross-validation (random vs time not stated in the part read) | Not stated | Accuracy (96.34% average), F-measure | None in the part read | Very small samples; accuracy headline |
| 4 | Gomes, Torres, Côrtes, Information and Software Technology 115, 2019 (DOI 10.1016/j.infsof.2019.07.009) | Survey of 27 severity-prediction studies up to 2017 | n/a | n/a | n/a | n/a | Finds the field dominated by text features and traditional ML; full text needed for its counts of metrics/validation |
| 5 | Hazra, Dwivedi, Mukherjee, arXiv 2207.00623 (2022) | ~273.5K Ubuntu Launchpad reports | **Temporal** (train 2017 H1, test 2018 H2) | Not stated | MAE / MSE / MAPE on "bug heat" (regression) | None; single runs | One of few studies with a time-based test set |
| 6 | Silva De Oliveira, MSc thesis, Polytechnique Montréal, 2024 | Eclipse + Mozilla Bugzilla | Stratified random 70/20/10 | Not stated | Accuracy (~90%), per-class F1, AUC | None stated | Binary; fine-tuned Llama 2 vs NB/kNN/SVC |
| 7 | Nice, MSc thesis, arXiv 2603.00004 (2025/26) | 88,682 Eclipse reports (Hugging Face dump) | 80/20 split + 3-fold CV (random vs time not stated) | Not stated | Accuracy (DistilBERT 90.48%) with F1 ~0.50 | None | Shows the accuracy/F1 gap: accuracy ~90% while best F1 is 0.517 |
| 8 | Kanatov, Bayan, Boranbayev, arXiv 2610.34127 (2026 preprint) | 20,000-report balanced sample of the Eclipse Hugging Face dump | Stratified random 80/20 | **No** - authors report 8.0% of test reports duplicate a training description | Macro-F1 (primary) + accuracy | **Yes** - paired bootstrap CIs, McNemar, Holm correction | Closest competitor. Strong statistics, but random split, balanced sampling (not natural class mix) and train-test duplicates. Finds fine-tuned Llama 3 ~= CodeBERT (0.526 vs 0.518), both above tuned TF-IDF (0.43-0.49) |
| 9 | Adel et al., Discover Applied Sciences, 2026 (our base paper) | 20,171 reports from one company (private) | Random 70/15/15 | Not stated; ~9,000 rows removed by an LSTM-based quality filter, and "rows that negatively impacted class distribution were also removed" | Accuracy (0.92 severity), precision, recall, F1 | None | Private data, rows removed to change the class distribution, accuracy headline |
| 10 | Gottumukkala et al., Scientific Reports, 2025 | Defect logs (root cause + defect/not-defect) | Algorithm 1 applies SMOTEENN to the full data before vectorisation and evaluation; no separate train/test step is shown in the algorithm | Duplicate removal is a preprocessing step | Accuracy / F1 (94-97%), Hamming loss, Jaccard | None | If resampling precedes the split, synthetic neighbours of test rows are in training: a leakage risk. Must be confirmed against the full text before citing it as leakage |
| 11 | Systematic mapping of issue-report classification, arXiv 2505.01469 (2025) | 46 studies, 2011-2024 | 27-29 fixed test sets, 17 cross-validation, **only 5 time-based** | n/a | F1 in 40 studies, accuracy 8, MCC 5 | **None of the studies is reported as using statistical tests** | Field-level evidence that time-aware splits and significance tests are rare |
| 12 | Bangash, Sahar, Hindle, Ali, arXiv 1911.06348 | Cross-project defect prediction | Compares time-agnostic vs time-aware evaluation | n/a | F-score, AUC, MCC | - | Conclusions about which model is best are not stable across time periods |

Also relevant but not a severity predictor: Schulte, Ledel, Herbold, Empirical Software Engineering 29:93 (2024) -
explanations (LIME/SHAP) for bug vs non-bug issue prediction; an example of the statistical practice EMSE expects
(pre-registered hypotheses, Wilcoxon / Mann-Whitney with effect sizes).

## Patterns (what the paper can say, with the evidence above)

1. **Random splits dominate; time-aware splits are rare.** 7 of the 9 primary severity studies in the table use random
   splits or cross-validation (1, 3, 6, 7, 8, 9, and 10 as far as stated); only Hazra et al. (5) tests on later data. The
   mapping study (11) finds 5 of 46 issue-classification studies with any time split.
2. **Accuracy is the headline metric in most studies, even with strong imbalance** (3, 6, 7, 9, 10). Study 7 illustrates
   the problem directly: ~90% accuracy next to an F1 of ~0.50.
3. **Significance testing is the exception.** Only study 8 reports paired tests; the mapping study (11) finds none.
4. **Duplicates and leakage are rarely controlled.** Only study 8 measures train-test duplication (8%); study 10's
   described pipeline resamples before evaluation; study 9 removes rows to change the class distribution.
5. **Labels are noisy and ordinal.** Study 2 shows up to half of duplicate buckets disagree on severity and recommends
   agreement measures; most later studies still treat severity as nominal and report precision/recall/accuracy.
6. **Baselines are often untuned or uncalibrated.** Study 8 tunes TF-IDF baselines but does not calibrate thresholds;
   none of the studies read calibrates decision thresholds on validation data. Our results show this choice alone can
   make a transformer look better (MSR 2013: +0.028 Macro-F1 vs the plain linear model, a tie vs the calibrated one).

## How our paper's protocol answers each pattern
- Temporal + rolling-origin + leave-one-product-out tests (pattern 1); random-vs-temporal comparison measured directly.
- Macro-F1 as headline, with QWK, MAE, MCC; accuracy reported only to show it misleads (pattern 2).
- Paired bootstrap on identical rows, Wilcoxon over folds, seeds reported (pattern 3).
- Exact-duplicate removal before splitting, leakage assertions, duplicate share reported (pattern 4).
- Ordinal models and ordinal metrics (QWK, MAE); label noise named as a threat (pattern 5).
- Validation-calibrated linear baselines (pattern 6).

## To do before submission
- Read the full texts of rows 3, 4, 6, 8, 10 and confirm each cell; get Gomes et al.'s counts of metrics/validation.
- Add 5-10 more severity papers from 2018-2025 (e.g. Ramay et al., IEEE Access 2019; CNN/BERT-based studies) using the
  same columns, ideally following a documented search string so the review is repeatable.

## Sources read for this draft
- Lamkanfi et al. 2010: https://scispace.com/pdf/predicting-the-severity-of-a-reported-bug-4c7rpw4xh0.pdf
- Tian et al. 2015: https://sailresearch.github.io/sail-website/data/pdfs/EMSE2015_OnTheUnreliabilityOfBugSeverityData.pdf
- Kukkar et al. 2019: https://pmc.ncbi.nlm.nih.gov/articles/PMC6651582/
- Gomes et al. 2019 (record): https://bv.fapesp.br/pt/publicacao/171329/bug-report-severity-level-prediction-in-open-source-software
- Hazra et al.: https://arxiv.org/pdf/2207.00623
- Silva De Oliveira 2024: https://publications.polymtl.ca/58326/1/2024_AndressaStefanySilvaDeOliveira.pdf
- Nice: https://arxiv.org/pdf/2603.00004
- Kanatov et al.: https://arxiv.org/pdf/2610.34127
- Mapping study: https://arxiv.org/html/2505.01469
- Bangash et al.: https://ar5iv.labs.arxiv.org/html/1911.06348
- Adel et al. 2026, Gottumukkala et al. 2025, Schulte et al. 2024: PDFs supplied by the author
