# SmartBank + GraphOracle-AI — Beginner installation guide (Windows, Linux, macOS)

No prior experience is assumed. Follow the steps in order. The first time takes 30–45 minutes, mostly downloads;
afterwards the demonstration runs **offline**.

> SmartBank is a small **fictional** banking application in Java. GraphOracle-AI is the **frozen** research model:
> it is applied as it is, never retrained. No paid API key, no GPU and no external AI service are needed.

## 1. Minimum hardware
Windows 10/11 64-bit, Ubuntu 22.04+ or macOS 13+; 8 GB RAM (16 GB recommended); 3 GB free disk; Internet for
the first installation only.

## 2. Install the software (once)
1. **Java 17 or newer**: https://adoptium.net → Temurin 17 (LTS). On Windows tick **"Set JAVA_HOME variable"**.
   Check in a terminal: `java -version` must show 17 (or 21).
2. **Python 3.11+**: https://www.python.org/downloads/. On Windows tick **"Add python.exe to PATH"**.
   Check: `python --version`.
3. **Git**: https://git-scm.com (defaults are fine). Check: `git --version`.
4. **Docker Desktop** (Windows: recommended for the GraphOracle-AI step): https://www.docker.com/products/docker-desktop.
   The GraphOracle-AI execution layer uses Linux process limits, so on Windows it runs in a Linux container
   (or in WSL).
5. Optional editor: IntelliJ IDEA Community or VS Code with the "Extension Pack for Java".

## 3. Get the project
Clone the public repository into a folder **without spaces or accents** (e.g. `C:\demo` or `~/demo`):
`git clone https://github.com/badrelkhalyly-etu-alt/GraphOracle-AI.git`
SmartBank is the `GraphOracle-AI/smartbank` folder; it is the working directory of every step below. The enclosing
repository (and its frozen model) is detected automatically. (A standalone SmartBank copy placed next to a
`GraphOracle-AI` folder also works.)

## 4. Run the demonstration
**Windows** — double-click the scripts in `scripts\windows`:
`01_check_environment` → `02_install_dependencies` (first time only) → `03_start_application` (http://localhost:8080)
→ `04_run_correct_tests` (all pass) → `05_run_defective_tests` (failures are **expected**) → `06_run_graphoracle`
(real frozen model, via Docker) → `07_generate_report` (interactive viewer) → `08_stop_application`.
`run_complete_demo.bat` runs them all.

**Linux / macOS / WSL**: `./run_complete_demo.sh`, or `./run_graphoracle_only.sh` for the GraphOracle-AI part only.

**Docker only**: `docker compose up --build` (application) and `docker compose run --rm graphoracle` (verification).

## 5. Open in IntelliJ IDEA
File › Open › select `smartbank` (Open as Project). Run `SmartBankApplication` with ▶; right-click
`smartbank-core/src/test/java` › Run 'All Tests'.

## 6. What you should see
The web application (dashboard, customers, accounts, deposits/withdrawals, transfers, commissions, history,
GraphOracle-AI reports page); `BUILD SUCCESS` for 04; 6 of 10 regression tests failing for 05 (they reveal defects
D1–D8); a split-screen viewer for 06/07 (source code, interactive graph, decision).

## 7. Troubleshooting
| Symptom | Fix |
|---|---|
| `java` not recognised | Reinstall Temurin with JAVA_HOME ticked, restart |
| `UnsupportedClassVersionError` | Java too old: install Java 17 |
| Maven `Could not resolve dependencies` | Check Internet, re-run 02 (first run only) |
| Python `No module named sklearn` | Re-run 02 |
| "GraphOracle-AI repository not found" | Re-run 02 or set `GRAPHORACLE_HOME` |
| "Frozen SEV checksum mismatch" | The model file was altered: restore it with `git checkout -- campaign/models` (or re-clone) |
| Port 8080 busy | Run 08, or start with `SMARTBANK_PORT=8090` |
| Docker daemon not reachable | Start Docker Desktop |
| "focal method not resolved" for an assertion | Known analyzer limitation (assertion on a local variable); listed in the report |

## 8. Offline use
After one complete run of 02 nothing else is downloaded: Maven keeps its libraries in `~/.m2`, Python in `.venv`.
Generated reports in `reports/` open without installing anything.
