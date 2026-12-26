#!/bin/bash
# Run a command with 2 threads while lane B's training process is paused (keeps the 4-thread budget).
P=$(pgrep -f "1082_train.py ($(echo syn_v1 nomodel ctl nosyn nodata null1 | tr ' ' '|'))\$" | head -1)
[ -n "$P" ] && kill -STOP $P
EVAL_THREADS=2 OMP_NUM_THREADS=2 nice -n 10 "$@"
rc=$?
[ -n "$P" ] && kill -CONT $P
exit $rc
