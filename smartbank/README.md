# SmartBank — GraphOracle-AI demonstration case study

SmartBank is a small, **fictional** banking application (Java 17, Spring Boot 3). The **frozen GraphOracle-AI
verifier** (semantic-evidence verifier, SEV) is applied to real JUnit assertions on SmartBank. The demonstration
shows the difference between an **incorrect test assertion** and a **genuine software defect**. It is the application
described in the [supplementary material](../supplementary-material/) (figures S0–S7, procedures A and B,
screenshots).

> SmartBank is a demonstration, **not a benchmark**. All data are fictional. Every probability, decision and graph
> comes from the real frozen model (`campaign/models/candidate_S3_text_soeg_exec.pkl`, SHA-256 `d5983b53…f318`,
> τ_V = 0.6846, τ_I = 1.0). That model is used unchanged: it is never retrained or re-thresholded. No business rule
> overrides it, and no expected decision is hard-coded. SmartBank results are not part of the experimental campaign
> of the paper.

## Contents

| Folder | Content |
|---|---|
| `smartbank-core/` | Framework-free business core. The Javadoc carries the requirements REQ-xxx (`docs/REQUIREMENTS.md`). It has two implementations: `src/main/java` (correct) and `src/defective/java`, which contains 8 documented defects (`defects/DEFECTS.md`). |
| `smartbank-app/` | Web application: Spring Web, Data JPA, H2, Thymeleaf, OpenAPI. It has the banking pages and the *GraphOracle-AI Analysis* and *End-to-End Workflow* pages, which only read engine outputs. |
| `graphoracle-oracles/` | 53 candidate JUnit 4 tests in categories A–F (`scenarios.csv`). They deliberately include incorrect assertions and are never part of the default build. |
| `graphoracle-bridge/` | Engine. `go_bridge.py` imports the research pipeline of this repository unchanged. `run_analysis.py` runs one analysis in its own directory. `export_run.py` writes the CFG/SOEG graphs and the reports. `make_viewer.py` builds the viewer. |
| `graphoracle-maven-plugin/` | `mvn graphoracle:analyze`, procedure A. It delegates inference to the Docker image. |
| `docker/`, `docker-compose.yml` | Application image and engine image. The engine image is Python 3.13, JDK 17 and Graphviz, with this repository at the pinned commit `c1d38cf`. |
| `lib/` | JUnit 4.12, Hamcrest 1.3 and JaCoCo, used by the execution layer (licences: `lib/THIRD_PARTY.md`). |
| `reports/original/` | Recorded reference results: decisions, traceability matrices and offline viewers. |
| `docs/` | Installation guides (`INSTALL_EN.md`, `INSTALL_FR.md`), requirements and viewer screenshots. |
| `scripts/`, `run_*` | Step-by-step scripts for Windows and Unix, plus complete demos. |

## Prerequisites
- Java 17 or newer.
- Git.
- Docker Desktop, started. Docker is required on Windows for the engine step, because the execution layer uses
  POSIX process limits.
- Python 3.11+ only for the local (non-Docker) mode on Linux, macOS or WSL.

No GPU, no paid API key and no external AI service are needed. The installation guide for beginners is
`docs/INSTALL_EN.md`, in French `docs/INSTALL_FR.md`.

## Reproduction

All commands are run from the `smartbank/` folder of a clone of this repository. On Linux and macOS, use `./mvnw`
instead of `.\mvnw.cmd`.

```bash
git clone https://github.com/badrelkhalyly-etu-alt/GraphOracle-AI.git
cd GraphOracle-AI/smartbank
```

**1. Build and test SmartBank**
```bash
.\mvnw.cmd test
```
This runs 13 regression tests: 10 for the business core and 3 for the application. All pass, and the build ends with
`BUILD SUCCESS`. To see the regression tests fail on the defective implementation, run
`scripts/*/05_run_defective_tests`; 6 of the 10 core tests fail, revealing defects D1–D8.

**2. Start the application** (fictional data, http://localhost:8080)
```bash
java -jar smartbank-app/target/smartbank-app-1.0.0.jar
```
The pages are: dashboard, customers, accounts, deposits and withdrawals, transfers, commissions, history, *GraphOracle-AI
Analysis* (`/analysis`) and *End-to-End Workflow* (`/analysis/workflow`).

The analysis page can start only two predefined operations: the JUnit tests, and the engine through
`docker compose run --rm graphoracle`. The browser has no access to a shell or to the Docker socket.

**3. Procedure A — Maven plugin**

Install the plugin once with `.\mvnw.cmd -f graphoracle-maven-plugin/pom.xml install`, then run:
```bash
.\mvnw.cmd graphoracle:analyze
```

**4. Procedure B — Docker**

Build the image once with `docker compose --profile tools build graphoracle`, then run:
```bash
docker compose run --rm graphoracle
```

Every run writes a **new** timestamped directory, `reports/maven/<run-id>` or `reports/docker/<run-id>`. A run never
overwrites another run or `reports/original`. It checks the SHA-256 of the frozen model before inference; exit code 2
means the integrity check failed. Linux, macOS and WSL can also use the local mode, `./run_graphoracle_only.sh`. The
enclosing repository is detected automatically; set `GRAPHORACLE_HOME` to use another checkout.

Both procedures use the **same** engine image. Agreement between them shows that the execution is reproducible; it is
not an independent validation.

## What one run produces, including the CFG and SOEG graphs

| Stage | What it does |
|---|---|
| 1. Integrity | SHA-256 of `candidate_S3_text_soeg_exec.pkl` against `campaign/models/FROZEN_S3.json`. |
| 2. Bridge, per variant | Extracts every assertion with `goanalyzer.instrument`; compiles; runs the candidate tests twice with JaCoCo; resolves the focal method; extracts its Javadoc (the requirement); builds the **CFG** with `goanalyzer.cfg.build_cfg`; builds the **SOEG** features with `goanalyzer.semantic_graph`; scores with the frozen SEV; applies the frozen decision policy. |
| 3. Viewer | `graphoracle_viewer_<variant>.html` and `traceability_matrix_<variant>.csv`. |
| 4. Export | Writes the files listed below. |

The export writes:
- `cfg/<variant>__<focal method>.dot` and `.svg`: the CFG of each focal method, exactly as extracted, coloured with
  the JaCoCo line coverage of the implementation under test. The CFG supports path inspection only; **it is not an
  input of the SEV**.
- `soeg/<variant>__<test>__<assertion>.dot` and `.svg`: the Semantic Oracle Evidence Graph of each assertion.
- `assertions.csv`, `predictions.csv`, `decisions.json`, `verification_<variant>.csv` and `.json`.
- `execution_metrics.json`, `verification_report.html`, `execution.log` and `run_manifest.json` (timings of each
  stage).
- `SHA256SUMS.txt`.

The `.svg` files are rendered with Graphviz `dot`, which is included in the Docker image. To regenerate an SVG by
hand, run `dot -Tsvg file.dot -o file.svg`.

The viewer is a single offline HTML file (Cytoscape.js). It has four views per oracle: A, the CFG; B, the SOEG; C, the
Test Evidence Graph; D, the coverage. It also has filters by action, and PNG and SVG export. The same graphs are
interactive in the application (`/analysis`).

## Check of this folder (2026-12-23, Windows 11, JDK 21, Docker Desktop)

| Check | Result |
|---|---|
| `.\mvnw.cmd test` | 13 tests, 0 failures. |
| Procedure A (`graphoracle:analyze`) | `BUILD SUCCESS` in 246 s. |
| Procedure B (`docker compose run --rm graphoracle`) | Exit code 0 in 242 s. 24 CFG and 104 SOEG SVG files. |
| Comparison with `reports/original` | 52/52 identical actions for both variants; maximum \|Δp\| = 0. |

## Observed behaviour of the frozen model (reported as is)

The defective implementation is under test, with 52 scored assertions. One assertion is excluded because its focal
method is not resolved: an assertion on a local variable.

| Indicator | Frozen SEV | Pass/fail filtering |
|---|---|---|
| Actions | ACCEPT 23, BUG_FINDING 12, HUMAN_REVIEW 17, REJECT 0 | — |
| Decision coverage | 0.673 | — |
| False acceptances (FAR) | 0.611 (11/18) | 0.444 |
| False rejections (FRR) | 0.000 | 0.294 |
| MCC (INVALID positive) | 0.026 | 0.256 |
| Bug-revealing tests kept | 10/10 (5 reported automatically, 5 sent to review) | 0/10 |

The correct implementation under test gives ACCEPT 25, BUG_FINDING 11 and HUMAN_REVIEW 16.

REJECT is not observed because the frozen invalidity threshold is τ_I = 1.0. HUMAN_REVIEW is never counted as an
automatic detection.

On SmartBank the SEV accepts **more** invalid oracles than pass/fail filtering, and its MCC is lower. It rejects no
valid oracle and keeps every bug-revealing test.

Central withdrawal scenario (defect D2, balance 850.00 instead of 800.00):

| Oracle | JUnit | p(valid) | Decision |
|---|---|---|---|
| 800 | FAIL | 0.7289 | BUG_FINDING (correct decision) |
| 700 | FAIL | 0.729 | BUG_FINDING (false bug report) |
| 850 | PASS | 0.9402 | ACCEPT (false acceptance) |

SmartBank's expected values are wrapped in `Money.of("...")`, so the SOEG literal features do not fire and the
decision is driven mostly by the execution outcome. The reference labels come from the correct implementation and
are **never** given to the model.

The scientific evaluation of GraphOracle-AI is the one of the paper and of `campaign/`, not this demonstration.

## Notes
- In the recorded reference results (`reports/original/*.json`, `*.html`), the metadata field `graphoracle_repo`,
  which held the absolute path of the repository in the environment where they were produced, reads
  `<GRAPHORACLE_HOME>`. No other value was changed.
- Licence: see `LICENSE`. Third-party libraries: `lib/THIRD_PARTY.md`.
