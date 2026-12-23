#!/bin/sh
set -e
. "$(dirname "$0")/common.sh"; cd "$SB"
"$PY" graphoracle-bridge/make_viewer.py defective
"$PY" graphoracle-bridge/make_viewer.py correct
echo "Open reports/graphoracle_viewer_defective.html in a browser."
