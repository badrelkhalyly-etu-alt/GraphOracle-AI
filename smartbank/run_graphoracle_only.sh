#!/bin/sh
# Runs only the GraphOracle-AI part (no Maven needed): bridge + viewer. Requires JDK 17+, Python venv, GraphOracle-AI.
set -e
D=$(cd "$(dirname "$0")" && pwd)/scripts/unix
sh "$D/06_run_graphoracle.sh" && sh "$D/07_generate_report.sh"
