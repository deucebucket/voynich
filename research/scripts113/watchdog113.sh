#!/bin/bash
# Relaunch a round-113 chain that is neither running nor DONE (systemd user timer r113-watchdog, every 10 min).
D=$(cd "$(dirname "$0")/.." && pwd)
for c in chain1 chain2; do
  LOG=$D/scripts113/logs/$c.log
  grep -q "$c DONE" $LOG 2>/dev/null && continue
  pgrep -f "scripts113/run113_$c.sh" >/dev/null && continue
  echo "$(date +%H:%M:%S) watchdog: relaunching $c" >> $LOG
  cd $D && nohup setsid scripts113/run113_$c.sh >/dev/null 2>&1 &
done
if grep -q "chain1 DONE" $D/scripts113/logs/chain1.log 2>/dev/null && grep -q "chain2 DONE" $D/scripts113/logs/chain2.log 2>/dev/null; then
  systemctl --user stop r113-watchdog.timer
fi
