#!/bin/bash
# Round 107 driver (resumable; every step skips finished work). Watchdog: results107/watchdog.sh
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONWARNINGS=ignore
echo $$ > results107/driver.pid
P="nice -n 10 python3"
if [ ! -f results107/voynich_ref.json ]; then
  $P scripts107/1070_voynich_ref.py 0 2 >> results107/run1070_stdout.txt 2>&1 &
  $P scripts107/1070_voynich_ref.py 1 2 >> results107/run1070_stdout.txt 2>&1; wait
  $P scripts107/1070_voynich_ref.py 0 1 >> results107/run1070_stdout.txt 2>&1
fi
[ -f results107/voynich_ref.json ] || exit 1
$P scripts107/1071_tune.py R1 >> results107/run_tune.txt 2>&1 &
$P scripts107/1071_tune.py R2 >> results107/run_tune.txt 2>&1; wait
$P scripts107/1071_tune.py R2cf >> results107/run_tune.txt 2>&1 &
$P scripts107/1071_tune.py R3 >> results107/run_tune.txt 2>&1; wait
$P scripts107/1072_eval.py 0 2 >> results107/run_eval.txt 2>&1 &
$P scripts107/1072_eval.py 1 2 >> results107/run_eval.txt 2>&1; wait
echo ALLDONE > results107/driver_done.txt
