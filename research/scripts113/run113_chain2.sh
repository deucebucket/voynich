#!/bin/bash
# Round 113 chain 2 (resumable): unpainted layers (two single-process shards, 1 thread each), then U1 and U2.
D=$(cd "$(dirname "$0")/.." && pwd)
LOG=$D/scripts113/logs/chain2.log
cd $D
for s in 0 1; do
  (R113_THREADS=1 PYTHONUNBUFFERED=1 nice -n 10 python3 scripts113/1134_layers.py unpaint --shard $s/2 2>&1 | grep --line-buffered -v -i "warn\|pynvml\|register_constant" >> $LOG) &
done
wait
echo "$(date +%H:%M:%S) unpaint pages done: $(ls $D/data113/unpaint/*.json | wc -l)" >> $LOG
R113_THREADS=2 PYTHONUNBUFFERED=1 nice -n 10 python3 scripts113/1135_unpaint_validate.py u1 --n 240 2>&1 | grep --line-buffered -v -i "warn\|pynvml\|register_constant" >> $LOG
R113_THREADS=2 PYTHONUNBUFFERED=1 nice -n 10 python3 scripts113/1135_unpaint_validate.py u2 2>&1 | grep --line-buffered -v -i "warn\|pynvml\|register_constant" >> $LOG
echo "$(date +%H:%M:%S) chain2 DONE" >> $LOG
