| Dr. P. A. Selvaraj
| Associate Professor, Department of Computer Science and Design
| Kongu Engineering College
| Perundurai, Erode 638060, Tamil Nadu, India
| kpsraj2001@kongu.ac.in

[Date of submission]

| The Editors-in-Chief
| *Information and Software Technology*
| Elsevier

Dear Editors,

We submit the manuscript **"Leak-Free Evaluation of Ordinal Bug Severity Prediction: Random Splits, Uncalibrated Baselines and the Limited Gains of Transformers"** for consideration as a research paper in *Information and Software Technology*.

Published bug-severity predictors often report accuracies above 90%. Most of these figures come from random train–test splits, accuracy on imbalanced data, untuned baselines and nominal treatment of an ordered label. Our study measures how much each of these choices changes the conclusions, on two public datasets from different periods: 210,116 Eclipse and Mozilla reports filed up to 2012 (MSR 2013), and a complete set of 71,607 Mozilla reports from 2021 to 2024 that we rebuilt from BugsRepo by fetching each description from Bugzilla.

The main findings are:

- A random split overstates Macro-F1 by about 0.07 on recent Mozilla data, more than any modelling choice we tested.
- Threshold calibration adds 0.02 to 0.04 Macro-F1 to a simple TF-IDF linear model.
- Ordinal models improve agreement with the severity order (quadratic weighted kappa) across held-out products, but not Macro-F1.
- Fine-tuned DistilRoBERTa models are at best level with a calibrated linear model; they look better only against an uncalibrated baseline.

The paper fits the journal's focus on improving software development practice through empirical evidence. It proposes LeakFree-Sev, a leak-free evaluation framework that combines deduplication before splitting; temporal, rolling-origin and leave-one-product-out tests; a threshold-calibrated nominal and ordinal linear baseline; and paired significance tests on identical test rows. All code and results are available in a public repository.

This manuscript is original, has not been published elsewhere and is not under consideration by any other journal. All authors have approved the manuscript and agree with its submission. The authors declare no competing interests. The use of an AI assistant in drafting the text is declared in the section before the reference list. Figures 1 and 2 were drawn with Microsoft Word shapes and Figures 3–6 with Matplotlib (Python).

Thank you for considering our work.

Yours sincerely,

| Dr. P. A. Selvaraj (corresponding author)
| on behalf of Meharunshiya S, Mohamed Abyaz M and Pravin K S
| Kongu Engineering College, Perundurai, Erode 638060, Tamil Nadu, India
