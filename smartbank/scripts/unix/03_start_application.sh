#!/bin/sh
. "$(dirname "$0")/common.sh"
cd "$SB"
P=${1:-correct}; MVNP=""; [ "$P" = defective ] && MVNP="-Pdefective"
./mvnw -q $MVNP -DskipTests install
(cd smartbank-app && nohup ../mvnw -q $MVNP spring-boot:run -Dspring-boot.run.profiles=$P > "$SB/build/app.log" 2>&1 & echo $! > "$SB/build/app.pid")
echo "SmartBank ($P) starting on http://localhost:8080 (log: build/app.log)"
