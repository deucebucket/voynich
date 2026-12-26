#!/bin/bash
# Chain used for the round-15 run: once the main battery has finished, run the post-hoc
# interleaved split, the ranking, the bootstrap and the tables.  One stage at a time, so
# never more than 4 worker processes.
cd "$(dirname "$0")/.."
while pgrep -f "153_battery.py half" >/dev/null; do sleep 10; done
python3 scripts15/153_battery.py even >> results15/battery_log.txt 2>&1
python3 scripts15/154_rank.py > results15/rank_log.txt 2>&1
python3 scripts15/155_bootstrap.py > results15/boot_log.txt 2>&1
python3 scripts15/156_summarize.py > results15/summarize_log.txt 2>&1
echo CHAIN_DONE
