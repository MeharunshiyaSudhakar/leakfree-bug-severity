#!/usr/bin/env bash
# Module 2 ablation grid. Each row changes ONE factor vs the proposed model. 5 seeds each.
S=${1:-runs/m1_temporal/splits}; O=${2:-runs/m2}
run(){ name=$1; shift; python scripts/train_multitask.py --splits $S --out $O/$name "$@"; }
run proposed        --ordinal --balance cb --logit-adjust 1.0 --calibrate
run nominal_sev     --no-ordinal --balance cb --logit-adjust 1.0 --calibrate
run no_balance      --ordinal --balance none --logit-adjust 1.0 --calibrate
run no_calibration  --ordinal --balance cb --logit-adjust 1.0
run single_sev      --tasks severity --ordinal --balance cb --calibrate
run single_comp     --tasks component --logit-adjust 1.0
run len128          --ordinal --balance cb --logit-adjust 1.0 --calibrate --max-length 128
