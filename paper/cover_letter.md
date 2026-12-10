| Dr. P. A. Selvaraj
| Associate Professor, Department of Computer Science and Design
| Kongu Engineering College
| Perundurai, Erode, Tamil Nadu, India
| kpsraj2001@kongu.ac.in

10 December 2026

| The Editors-in-Chief
| *Empirical Software Engineering*
| Springer

Dear Editors,

We submit the manuscript **"Leak-Free Evaluation of Ordinal Bug Severity Prediction: Random Splits, Uncalibrated Baselines and the Limited Gains of Transformers"** for consideration as a research article in *Empirical Software Engineering*.

Published bug-severity predictors often report accuracies above 90%. Most of these figures come from random train–test splits, accuracy on imbalanced data, untuned baselines and nominal treatment of an ordered label. Our study measures how much each of these choices changes the conclusions. It uses two public datasets from different periods: 210,116 Eclipse and Mozilla reports filed up to 2012 (MSR 2013), and a complete set of 71,607 Mozilla reports from 2021 to 2024, which we rebuilt from BugsRepo by fetching each description from Bugzilla.

The main findings are:

- A random split overstates Macro-F1 by about 0.07 on recent Mozilla data. This is more than any modelling choice we tested.
- Threshold calibration (tuning decision thresholds on validation data) adds 0.02 to 0.04 Macro-F1 to a simple TF-IDF linear model.
- Ordinal models improve agreement with the severity order (quadratic weighted kappa) across held-out products, but not Macro-F1.
- Fine-tuned DistilRoBERTa models are at best level with a calibrated linear model; they look better only against an uncalibrated baseline.

We believe the paper fits *Empirical Software Engineering* because it is a reproducible empirical study of evaluation practice. It proposes LeakFree-Sev, a leak-free evaluation framework that combines deduplication before splitting; temporal, rolling-origin and leave-one-product-out tests; a threshold-calibrated nominal and ordinal linear baseline; and paired significance tests on identical test rows. All code and results are available in a public repository, and the data will be deposited on Zenodo upon acceptance.

This manuscript is original, has not been published elsewhere and is not under consideration by any other journal. All authors have approved the manuscript and agree with its submission. The authors declare no competing interests. The use of an AI assistant in drafting the text is stated in the Declarations at the end of the manuscript. Figures 2–4 were created with Matplotlib (Python) and are supplied as EPS and TIFF files; Fig. 1 is drawn with Microsoft Word shapes inside the manuscript file.

Thank you for considering our work.

Yours sincerely,

| Dr. P. A. Selvaraj (corresponding author)
| Associate Professor, Department of Computer Science and Design
| on behalf of Meharunshiya S, Mohamed Abyaz M and Pravin K S
| Kongu Engineering College, Perundurai, Erode, Tamil Nadu, India
| 