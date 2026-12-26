#!/bin/bash
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
# Round 108 training queue: two lanes x 2 threads (4 threads total), nice 10, every run resumable.
#   bash scripts108/run108.sh A   |   bash scripts108/run108.sh B
cd "$(dirname "$0")"
MAIN=${VOYNICH_MAIN:-$(cd .. && pwd)}   # checkout holding var/ (git-ignored logs)
export TRAIN_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
case "$1" in
  A) RUNS="syn_big full noline noaug null0 null2" ;;
  B) RUNS="syn_v1 nomodel ctl nosyn nodata null1" ;;
esac
LOG=$MAIN/var/round108/logs/lane$1.log
for r in $RUNS; do
  if grep -q '"DONE"' $MAIN/var/round108/logs/$r.log 2>/dev/null; then continue; fi
  if [ "$r" = nodata ] || [ "$r" = full ]; then
    until grep -q '"DONE"' $MAIN/var/round108/logs/syn_big.log 2>/dev/null; do sleep 60; done
  fi
  echo "$(date +%T) start $r" >> $LOG
  nice -n 10 python3 1082_train.py $r >> $LOG 2>&1
  echo "$(date +%T) end $r rc=$?" >> $LOG
done
echo "$(date +%T) lane $1 finished" >> $LOG
