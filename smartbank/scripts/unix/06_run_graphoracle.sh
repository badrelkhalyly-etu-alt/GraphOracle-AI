#!/bin/sh
set -e
. "$(dirname "$0")/common.sh"; cd "$SB"
"$PY" graphoracle-bridge/go_bridge.py --under-test defective
"$PY" graphoracle-bridge/go_bridge.py --under-test correct
