#!/bin/bash
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
# Round 113 chain 1 (resumable): accounting pass 1 then SAM, on the pages the v2 book run has reached; repeats until
# every page has a segmentation. Threads: accounting 1 worker x 2, SAM 2. Log: scripts113/logs/chain1.log
D=$(cd "$(dirname "$0")/.." && pwd)
LOG=$D/scripts113/logs/chain1.log
cd $D
MAIN=${VOYNICH_MAIN:-$D}   # checkout holding var/ and library/ (git-ignored)
while true; do
  R113_THREADS=2 nice -n 10 python3 scripts113/1131_accounting.py --pass 1 --workers 1 --require-v2 >> $LOG 2>&1
  nice -n 10 python3 scripts113/1132_segment.py --threads 2 2>&1 | grep --line-buffered -v -i "warn\|pynvml\|register_constant\|Loading weights" >> $LOG
  n_seg=$(ls $MAIN/var/r113/seg/*.json 2>/dev/null | wc -l)
  n_all=$(ls $MAIN/library/manuscripts/voynich/source/*.jpg | wc -l)
  echo "$(date +%H:%M:%S) chain1 loop: seg $n_seg / $n_all" >> $LOG
  [ "$n_seg" -ge "$n_all" ] && break
  sleep 120
done
echo "$(date +%H:%M:%S) chain1 DONE" >> $LOG
