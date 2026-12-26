#!/bin/sh
# Round 14 run order.  One job at a time, 4 worker processes (see positional/common.py).
cd "$(dirname "$0")" || exit 1
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 140_criteria.py --keep
python3 142_profile.py > ../results14/log_142.txt 2>&1
python3 143_names.py > ../results14/log_143.txt 2>&1
python3 141_positive_controls.py > ../results14/log_141.txt 2>&1
python3 145_start_bound.py > ../results14/log_145.txt 2>&1
