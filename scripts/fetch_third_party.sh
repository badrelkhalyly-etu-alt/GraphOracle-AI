#!/usr/bin/env bash
# Fetches the external, non-redistributed inputs needed to REBUILD the dataset from scratch.
# The processed dataset itself is versioned in datasets/processed, so this is only needed
# for full re-execution of experiments/build_dataset.py.
set -euo pipefail
T=${1:-third_party}; mkdir -p "$T"/jars "$T"/jacoco
git clone --depth 1 https://github.com/rjust/defects4j.git "$T/defects4j"
git clone https://github.com/apache/commons-lang.git "$T/commons-lang"
git clone https://github.com/apache/commons-math.git "$T/commons-math"
cp "$T"/defects4j/framework/projects/Codec/lib/junit/junit/4.12/junit-4.12.jar \
   "$T"/defects4j/framework/projects/Codec/lib/org/hamcrest/hamcrest-core/1.3/hamcrest-core-1.3.jar \
   "$T"/defects4j/framework/projects/Collections/lib/easymock-2.0.jar "$T/jars/"
curl -sL -o "$T/jacoco.zip" https://github.com/jacoco/jacoco/releases/download/v0.8.12/jacoco-0.8.12.zip
unzip -qo "$T/jacoco.zip" -d "$T/jacoco"
# JDK 8 (Temurin) is provided by the java-runner image; for local runs:
#   curl -sL https://github.com/adoptium/temurin8-binaries/releases/download/jdk8u432-b06/OpenJDK8U-jdk_x64_linux_hotspot_8u432b06.tar.gz | tar xz -C "$T"
git clone --depth 1 https://github.com/darthdaver/llm-prompts-empirical-study.git "$T/molinelli-ase2025"
echo "done: export GO_JARS=$T/jars GO_JACOCO=$T/jacoco/lib GO_D4J=$T/defects4j/framework/projects"
