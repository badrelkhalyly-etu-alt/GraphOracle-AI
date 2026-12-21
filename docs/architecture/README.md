# Architecture

```
            +-------------------+      REST       +--------------------+    HTTP     +------------------------+
 browser -> | frontend          | ---- /api ----> | backend (Node.js)  | ----------> | engine (FastAPI)        |
            | React+TS+Cytoscape|                 | Express + pg       |             | goengine + goanalyzer   |
            +-------------------+                 +---------+----------+             | CFG, features, models,  |
                                                            |                        | typed decisions         |
                                                   PostgreSQL (runs, verifications,   +------------------------+
                                                   provenance)                         never executes Java
                                                                                                 
            java-runner (profile "experiments"): JDK 8, no network, read-only rootfs, tmpfs, 2 CPU, 2 GB,
            cap_drop ALL — compiles and executes untrusted Java to (re)build datasets.
```

| Layer | Path | Key modules |
|---|---|---|
| Java analysis | `java-analyzer/goanalyzer` | `parse.py` (tree-sitter), `cfg.py` (CFG + GraphML/JSON), `instrument.py` (soft assertions, candidate oracles), `execution.py` (sandboxed javac/java, JaCoCo), `mutation.py` (B3) |
| Java runtime | `java-analyzer/runtime/org/graphoracle` | `GORec` (per-assertion recorder), `GORunner` (JUnit 4 runner) |
| Decision engine | `decision-engine/goengine` | `features.py` (Φ, leakage guard), `models.py` (Tier-1 verifier, baselines), `decisions.py` (Boolean/Choice/Score, rules R1–R5, providers), `metrics.py`, `api.py`, `schemas/*.json` |
| Experiments | `experiments/` | `build_dataset.py`, `run_experiments.py`, `external_validation.py`, `train_final.py`, `make_figures.py`, `paper_numbers.py` |
| Adapters | `datasets/adapters/` | `molinelli_ase2025.py` (different schema → GraphOracle-AI instance schema) |
| Platform | `backend/`, `frontend/` | 14 screens, demo mode from stored snapshot (`frontend/public/demo`) |

## Why tree-sitter for the CFG (tool selection)

| Candidate | Level | Needs a build | Error tolerant | Keeps Javadoc/lines | Verdict |
|---|---|---|---|---|---|
| JavaParser | source AST | no | partially | yes | good alternative; no CFG out of the box |
| ASM | bytecode | yes | no | no (lines only) | loses requirement link |
| SootUp / WALA | IR (Jimple / SSA) | yes (classpath) | no | partial | precise but heavy; fails on non-compiling AI code |
| **tree-sitter-java** | concrete syntax tree | **no** | **yes** | **yes** | **selected**: AI-generated tests often do not compile; source lines are required to map JaCoCo coverage and Javadoc |

The CFG is built by our own visitor (`cfg.py`) on top of the syntax tree; constructs and approximations are
documented in the module header and validated by `tests/unit/test_cfg.py`.

## Providers

`LocalDecisionProvider` (default, CPU, no network). `OptionalExternalDecisionProvider` is disabled unless an
endpoint, a key, a positive budget and `GO_EXTERNAL_PERMISSION=granted` are all set; no proprietary request
format is hard-coded and no mock is ever reported as a measurement of an external service.
