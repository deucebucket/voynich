#!/bin/bash
# Round 109 full run: pairwise relabelling (controls first, Voynich last), then H3K mixture.
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
nice -n 10 python3 -u 1091_pairs.py >> run_pairs.out 2>&1
nice -n 10 python3 -u 1092_mix.py >> run_mix.out 2>&1
echo "RUN109 DONE $(date)" >> run_mix.out
