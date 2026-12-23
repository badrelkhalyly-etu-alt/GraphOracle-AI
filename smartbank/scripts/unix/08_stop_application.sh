#!/bin/sh
. "$(dirname "$0")/common.sh"
[ -f "$SB/build/app.pid" ] && kill "$(cat "$SB/build/app.pid")" 2>/dev/null; pkill -f "spring-boot:run" 2>/dev/null
echo "SmartBank stopped."
