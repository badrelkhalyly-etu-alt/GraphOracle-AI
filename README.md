# GraphOracle-AI

**Graph-guided probabilistic oracle verification for AI-generated software tests — an open-source framework.**

A passing test may protect a defect; a failing test may be the only evidence of one. GraphOracle-AI verifies a
test *oracle* (assertion) independently of the tool that generated it. It fuses four evidence channels —
requirement (Javadoc), assertion, control-flow graph of the focal method with the region executed by the test,
and the outcome on the implementation under test — into calibrated **Boolean / Choice / Score** decisions,
separates the semantic verdict (`VALID` / `INVALID` / `UNKNOWN`) from the action
(`ACCEPT` / `REJECT` / `BUG_FINDING` / `HUMAN_REVIEW`) and abstains when unsure. Runs on CPU, no paid API.

## What is in the repository

| Path | Content |
|---|---|
| `java-analyzer/` | tree-sitter CFG extractor, soft-assertion instrumentation, sandboxed Java execution, JaCoCo, lightweight mutation; Java runtime (`GORec`, `GORunner`) |
| `decision-engine/` | features Φ(R,T,A,G,E) with leakage guard, Tier-1 verifier (nested grouped validation, Platt calibration, frozen abstention threshold), baselines B1–B4, typed decisions, local and optional external providers, FastAPI service, JSON schemas |
| `datasets/` | **GO-D4J** real-bug oracle dataset (release files + per-bug records + inclusion log + checksums), **LLM-generated oracle corpus** (E3), **adapter** for the Molinelli et al. (ASE 2025) dataset (instances not redistributed: no licence) — see [`datasets/README.md`](datasets/README.md) |
| `experiments/` | dataset construction, main evaluation (RQ1–RQ4), external validation, final training, figures, paper numbers |
| `results/` | every raw out-of-fold prediction, held-out typed decisions, tables, figures, run manifest |
| `notebooks/` | 8 executed notebooks (`01`…`08`), Colab-compatible, reuse the repository code |
| `backend/` `frontend/` | Node/Express + PostgreSQL API; React + TypeScript + Cytoscape.js platform with 14 screens and an offline demo mode |
| `paper/` | IEEE manuscript (XeLaTeX); every number is generated from `results/` (`results_macros.tex`) |
| `docs/` | architecture, CFG tool selection, methodology |

## Quick start

```bash
# 1. Python core (CPU)
pip install -r requirements.txt
export PYTHONPATH=$PWD/java-analyzer:$PWD/decision-engine
make test            # 30 Python tests + Node API tests
make experiments     # grouped CV, baselines, ablations   (~20 min on 2 cores)
make external        # Commons Math + Molinelli et al. via adapter
make figures train demo-export notebooks

# 2. Full platform
docker compose up --build          # http://localhost:5173  (API :4000, engine :8000)

# 3. No backend at all (defense demo from the stored snapshot)
cd frontend && npm install && npx vite   # then open http://localhost:5173/?demo=1
```

Rebuilding GO-D4J from scratch requires JDK 8 and the third-party inputs fetched by
`scripts/fetch_third_party.sh`, then `make dataset` (or the sandboxed `java-runner` compose profile).

## Headline results (GO-D4J/Lang, 803 oracles, 41 bugs, 31 independent components; 3×5 grouped CV)

| method | coverage | sel. risk | macro-F1 | FAR | FRR | bug detection |
|---|---|---|---|---|---|---|
| B1 pass/fail filtering | 1.000 | 0.223 | 0.771 | 0.198 | 0.238 | 0.000 |
| B2 coverage filtering | 1.000 | 0.246 | 0.750 | 0.195 | 0.277 | 0.000 |
| B3 mutation filtering | 1.000 | 0.223 | 0.771 | 0.198 | 0.238 | 0.000 |
| GraphOracle-AI, no abstention (A4) | 1.000 | 0.197 | 0.794 | 0.229 | 0.176 | 0.396 |
| **GraphOracle-AI (B7)** | 0.291 | 0.181 | 0.704 | **0.097** | **0.027** | 0.090 |
| B7 without CFG (A1) | 0.393 | 0.115 | 0.726 | 0.083 | 0.023 | 0.090 |

Reading: without abstention the verifier recovers bug-revealing (red but right) oracles that filters discard;
with abstention it halves false acceptance at the price of human review. Execution evidence dominates, the CFG
contributes modestly (and does not improve the abstention ranking), and implementation-derived (green but wrong)
oracles are not recognised automatically — they are routed to review instead of being accepted. Full details,
confidence intervals, paired tests and external validation: `results/tables/`, `results/consolidation/`, `paper/`.

### Consolidation studies (`experiments/consolidation.py`, `experiments/consolidation_report.py`)

| study | main finding |
|---|---|
| CFG representation (global / slice / slice+deps / global+slice) | assertion-level slicing improves the risk–coverage trade-off on LLM tests (G4: coverage 0.463, risk 0.030); on GO-D4J the no-CFG view A1 keeps the lowest AURC (0.152) |
| Calibration (none / Platt / isotonic / temperature × point / bound threshold rule) | the Clopper–Pearson bound rule lowers selective risk (B7 Platt 0.181 → 0.154); isotonic gives the best Brier (0.166); no post-hoc method reaches coverage > 0.205 at risk ≤ 0.10 |
| LLM-generated tests (E3, 20 classes, 103 oracles, never used for training) | pass/fail filtering rejects 14.7 % of valid oracles; GraphOracle-AI sends most red-but-valid oracles to review or BUG_FINDING |
| Perturbation-artifact probe | a classifier on surface features separates construction variants (AUC 0.823 overall) but not within passing/failing strata (0.406 / 0.543) |
| Molinelli et al. adapter audit | 13,602 datapoints → 2,613 mapped → 2,005 instances; labels are constructed, not executed; 9/60 manually reviewed focal resolutions questionable |
| Cost sensitivity | abstention pays off over pass/fail filtering when false acceptance costs ≳ 15× a human review (illustrative ratios only) |

## Scientific integrity notes

* Ground truth = differential execution on Defects4J buggy/fixed versions (2 runs each); the fixed version is never a feature.
* Bugs sharing test methods or focal methods are merged into components; all splits are component-level.
* Calibration, model selection and thresholds use inner out-of-fold predictions only.
* Main candidate oracles are derived from developer tests (implementation-derived, flipped, swapped). A separate corpus of
  genuinely LLM-generated tests (E3) was produced by Claude Opus 5.5 (single zero-shot completion; Defects4J likely in its
  training data); open-source models were unreachable from the build environment —
  `experiments/llm_corpus/generate_open_source.py` reproduces the protocol with a local Ollama model.
* Pretrained encoders (Tier 2) and QLoRA (Tier 3) were **not executed**: model hubs were unreachable. They are not part
  of any reported result.
* Third-party data without a licence (Molinelli et al.) is not redistributed.
* The local engine is inspired by typed decision models such as TypeSafe's Jev; it shares no code, weights, data
  or interface with Jev and makes no claim about it. The optional external provider is disabled unless explicitly configured.

## Citation

See `CITATION.cff`.
