# Shared settings for the Unix scripts
SB=$(cd "$(dirname "$0")/../.." && pwd)
# SmartBank inside the GraphOracle-AI repository (smartbank/ folder): use the enclosing checkout.
if [ -z "$GRAPHORACLE_HOME" ] && [ -f "$SB/../campaign/models/FROZEN_S3.json" ]; then GRAPHORACLE_HOME=$(cd "$SB/.." && pwd); fi
export GRAPHORACLE_HOME="${GRAPHORACLE_HOME:-$SB/../GraphOracle-AI}"
if [ -z "$GO_JDK_HOME" ]; then
  if [ -n "$JAVA_HOME" ]; then GO_JDK_HOME="$JAVA_HOME"; else GO_JDK_HOME=$(dirname "$(dirname "$(readlink -f "$(command -v java)")")"); fi
fi
export GO_JDK_HOME
PY="$SB/.venv/bin/python"
