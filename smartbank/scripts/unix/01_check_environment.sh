#!/bin/sh
. "$(dirname "$0")/common.sh"
echo "=== SmartBank environment check ==="
java -version 2>&1 | head -1 || echo "[MISSING] Java 17+"
python3 --version || echo "[MISSING] Python 3.11+"
git --version || echo "[MISSING] Git"
docker --version 2>/dev/null || echo "[OPTIONAL] Docker"
echo "JDK used by GraphOracle-AI: $GO_JDK_HOME"
