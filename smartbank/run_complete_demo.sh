#!/bin/sh
# Complete demonstration (Linux/macOS/WSL)
set -e
D=$(cd "$(dirname "$0")" && pwd)/scripts/unix
mkdir -p "$(dirname "$D")/../build"
sh "$D/01_check_environment.sh"
sh "$D/02_install_dependencies.sh"
sh "$D/04_run_correct_tests.sh"
sh "$D/05_run_defective_tests.sh"
sh "$D/06_run_graphoracle.sh"
sh "$D/07_generate_report.sh"
sh "$D/03_start_application.sh" correct
