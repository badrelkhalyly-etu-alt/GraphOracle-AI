#!/usr/bin/env bash
# Builds the execution toolchain needed for differential execution (E6, dataset rebuilds) under $1 (default
# ./toolchain): JDK 8 (Temurin 8u432), JaCoCo 0.8.12, Defects4J metadata/patches, Apache Commons repositories (full
# history) and per-project test jars taken from Defects4J's project libraries. Sources: GitHub only.
set -euo pipefail
T=$(realpath -m "${1:-toolchain}"); mkdir -p "$T"; cd "$T"
[ -x jdk8/bin/java ] || { curl -sL https://github.com/adoptium/temurin8-binaries/releases/download/jdk8u432-b06/OpenJDK8U-jdk_x64_linux_hotspot_8u432b06.tar.gz | tar xz && mv jdk8u432-b06 jdk8; }
[ -d jacoco/lib ] || { curl -sL -o jacoco.zip https://github.com/jacoco/jacoco/releases/download/v0.8.12/jacoco-0.8.12.zip && unzip -qo jacoco.zip -d jacoco; }
[ -d defects4j ] || git clone -q --depth 1 https://github.com/rjust/defects4j.git defects4j
for r in lang math cli csv codec; do [ -d commons-$r ] || git clone -q https://github.com/apache/commons-$r.git commons-$r; done
D=defects4j/framework/projects
mkdir -p jars; cp $D/Codec/lib/junit/junit/4.12/junit-4.12.jar $D/Codec/lib/org/hamcrest/hamcrest-core/1.3/hamcrest-core-1.3.jar $D/Collections/lib/easymock-2.0.jar jars/
for P in Cli Csv Codec; do mkdir -p jars_$P; find $D/$P/lib -name '*.jar' -exec cp {} jars_$P/ \; ; cp -n jars/*.jar jars_$P/; done
echo "export GO_TOOLCHAIN=$T"
