#!/bin/sh
set -e
. "$(dirname "$0")/common.sh"
cd "$SB"
./mvnw -q -DskipTests install
[ -d .venv ] || python3 -m venv .venv
"$PY" -m pip install -q -r graphoracle-bridge/requirements.txt
if [ "$GRAPHORACLE_HOME" = "$(cd "$SB/.." && pwd)" ]; then
  echo "Using the enclosing GraphOracle-AI repository: $GRAPHORACLE_HOME (frozen model checked by SHA-256 at every run)"
else
  [ -d "$GRAPHORACLE_HOME" ] || git clone -q https://github.com/badrelkhalyly-etu-alt/GraphOracle-AI.git "$GRAPHORACLE_HOME"
  git -C "$GRAPHORACLE_HOME" checkout -q c1d38cfd22d72e437868ae2e2ae872412d0a8c74
fi
echo "Done. Later runs work offline."
