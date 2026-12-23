#!/bin/sh
. "$(dirname "$0")/common.sh"; cd "$SB" && ./mvnw -Pdefective -pl smartbank-core test -Dmaven.test.failure.ignore=true
echo "Failures are expected on the defective implementation (defects/DEFECTS.md)."
