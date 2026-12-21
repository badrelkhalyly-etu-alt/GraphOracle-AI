# Sandbox image used to (re)build the real-bug dataset. JDK 8 is required by Defects4J subjects.
FROM eclipse-temurin:8-jdk
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-pip git patch curl unzip && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt ./
RUN pip3 install --no-cache-dir --break-system-packages -r requirements.txt || pip3 install --no-cache-dir -r requirements.txt
COPY java-analyzer java-analyzer
COPY decision-engine decision-engine
COPY experiments experiments
COPY scripts scripts
ENV GO_JDK_HOME=/opt/java/openjdk GO_JARS=/data/jars GO_JACOCO=/data/jacoco/lib
# third_party/ (mounted read-only at /data) is filled by scripts/fetch_third_party.sh
CMD ["python3", "experiments/build_dataset.py", "--project", "Lang", "--work", "/work"]
