#!/bin/bash
cd "$(dirname "$0")/.."
while pgrep -f "152c_battery.py even" >/dev/null; do sleep 10; done
python3 scripts15c/152c_battery.py even > results15c/log_even2.txt 2>&1
python3 scripts15c/153c_rank.py --control-only > results15c/log_control.txt 2>&1
python3 scripts15c/152c_battery.py full mid k5 > results15c/log_fullmid.txt 2>&1
python3 scripts15c/153c_rank.py > results15c/log_rank1.txt 2>&1
python3 scripts15c/152c_battery.py trans > results15c/log_trans.txt 2>&1
python3 scripts15c/153c_rank.py > results15c/log_rank2.txt 2>&1
python3 scripts15c/154c_bootstrap.py > results15c/log_boot.txt 2>&1
python3 scripts15c/155c_summarize.py > results15c/log_summary.txt 2>&1
echo done > results15c/chain_done
