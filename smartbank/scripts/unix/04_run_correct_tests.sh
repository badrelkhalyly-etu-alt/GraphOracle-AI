#!/bin/sh
. "$(dirname "$0")/common.sh"; cd "$SB" && ./mvnw verify
