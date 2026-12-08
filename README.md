# Leak-free evaluation of ordinal bug severity prediction

Code and results for the paper *"Leak-Free Evaluation of Ordinal Bug Severity Prediction: Random Splits,
Uncalibrated Baselines and the Limited Gains of Transformers"* (Meharunshiya S, Mohamed Abyaz M, Pravin K S,
P. A. Selvaraj; Kongu Engineering College; submitted to *Empirical Software Engineering*).

Main findings:
- A random split overstates Macro-F1 by about 0.07 on recent Mozilla data.
- Calibrating decision thresholds on validation data adds 0.02–0.04 Macro-F1.
- No fine-tuned transformer beats a calibrated TF-IDF linear model by more than 0.01 Macro-F1.

## Repository layout

| Path | Contents |
|---|---|
| `ordtriage/` | Library: data preparation and deduplication, leak-free splits, linear and ordinal models, calibration, metrics, statistical tests |
| `scripts/` | Command-line entry points: data conversion, Bugzilla description fetch, experiments, transformer training, paired tests, reports |
| `tests/` | Unit tests (`pytest tests`) |
| `results/` | MSR 2013 results: temporal, leave-one-product-out, rolling origin, MLP, figures (`RESULTS.md`), transformer results (`TRANSFORMER_FROM_KAGGLE.md`) |
| `results_bugsrepo_bmo/` | Complete BugsRepo (71,607 Mozilla reports) results: linear models and transformer runs |
| `results_bugsrepo/`, `results_bugsrepo_full/` | Results on the two smaller BugsRepo text subsets, plus random-vs-temporal split comparison |
| `docs/EVALUATION_PRACTICE_REVIEW.md` | Review of evaluation practice in 12 related studies |
| `paper/` | Manuscript (`.docx`/`.pdf`), title page, figures (EPS/TIFF/PNG) and the script that draws them |

## Reproducing the results

All experiments were run in Kaggle notebooks (CPU for the linear models, 2× NVIDIA T4 GPU for the transformers).

```bash
pip install -r requirements.txt
export PYTHONPATH=.

# MSR 2013 (Eclipse + Mozilla titles)
python scripts/convert_msr2013.py --download --out data/msr2013.csv
python scripts/run_module3.py temporal --data data/msr2013.csv --out results
python scripts/run_module3.py lopo     --data data/msr2013.csv --out results
python scripts/run_module3.py rolling  --data data/msr2013.csv --out results
python scripts/run_module3.py mlp      --data data/msr2013.csv --out results
python scripts/run_module3.py report   --out results
python scripts/split_inflation.py --data data/msr2013.csv --out results_msr2013

# Complete BugsRepo: metadata from Zenodo, descriptions (comment 0) from the public Bugzilla REST API
python scripts/fetch_bmo_descriptions.py --meta <BugsRepo meta CSV> --out data/bmo_descriptions.csv
python scripts/convert_bugsrepo.py --meta <BugsRepo meta CSV> --text data/bmo_descriptions.csv \
    --out data/bugsrepo_bmo.csv --text-col text --text-id-col bug_id --text-time-col creation_time --max-chars 2000
python scripts/run_module3.py temporal --dataset bugsrepo_bmo --data data/bugsrepo_bmo.csv --out results_bugsrepo_bmo

# Transformers (GPU): build the leak-free splits, then train the three variants
python scripts/run_module1.py --data data/bugsrepo_bmo.csv --out runs/m1_bugsrepo_bmo
COMMON="--splits runs/m1_bugsrepo_bmo/splits --max-length 128 --epochs 5 --patience 2 --logit-adjust 1.0 --calibrate --seeds 0 1 2"
python scripts/train_multitask.py $COMMON --out runs/m2b/proposed
python scripts/train_multitask.py $COMMON --no-ordinal --out runs/m2b/nominal_sev
python scripts/train_multitask.py $COMMON --tasks severity --out runs/m2b/single_sev
python scripts/paired_vs_linear.py --root . --runs "runs/m2b/*/seed*/predictions.csv"
```

MSR 2013 transformer runs use `--max-length 64` and the splits in `runs/m1_temporal/splits`.

## Leak-free protocol

Every run applies the protocol in this order:

1. Texts are normalised and exact duplicates are dropped before any split.
2. Data are split by time into 70% train, 10% validation and 20% test.
3. The run stops if any text, or any later-in-time report, leaks into training.
4. All tuning, including the regularisation strength, decision thresholds and transformer checkpoints, uses the validation set only.
5. Robustness is checked with rolling-origin windows and leave-one-product-out folds.
6. Comparisons use paired bootstrap tests on identical test rows and Wilcoxon tests over folds.

## Data

- **MSR 2013:** the Eclipse and Mozilla defect-tracking dataset (Lamkanfi et al. 2013).
- **BugsRepo metadata:** Acharya and Ginde (2025).
- **BugsRepo descriptions:** fetched from https://bugzilla.mozilla.org in December 2026, covering 99.86% of the labelled defects.

Large data files are not stored in this repository. The scripts above rebuild them.
