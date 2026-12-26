#!/bin/bash
# cron watchdog: restart the driver if it died before finishing
D="$(cd "$(dirname "$0")" && pwd)"
[ -f "$D/driver_done.txt" ] && exit 0
if [ -f "$D/driver.pid" ] && kill -0 "$(cat "$D/driver.pid")" 2>/dev/null; then exit 0; fi
echo "$(date) restart" >> "$D/watchdog_log.txt"
nohup "$D/driver.sh" > /dev/null 2>&1 &
