# GraphOracle-AI

**Beyond pass/fail filtering: uncertainty-aware verification of test oracles for AI-assisted software testing.**

![status](https://img.shields.io/badge/artifact-research%20prototype-blue) ![python](https://img.shields.io/badge/python-3.10%E2%80%933.13-informational) ![license](https://img.shields.io/badge/license-MIT-green)

## 1. Abstract

LLM-based test generators produce assertions (test *oracles*) that may encode the behaviour of the code as written
instead of the intended behaviour. The usual safeguard — keep the tests that pass, drop the ones that fail — accepts
wrong oracles that agree with a bug and discards the failing tests that are the only evidence of one.
GraphOracle-AI verifies each oracle **independently of the generator** from four evidence channels (requirement,
assertion, control-flow / semantic oracle evidence graph, execution outcome), returns a calibrated probability that the
oracle is valid, and turns it into an operational action — `ACCEPT`, `REJECT`, `BUG_FINDING` or `HUMAN_REVIEW` —
under an explicit cost model. On a pre-registered confirmatory corpus (Apache Commons CLI, CSV and Codec; 210 oracles,
52 bug-revealing; 89 invalid oracles derived from developer assertions) every GraphOracle-AI configuration lowers false acceptances and false rejections relative
to pass/fail filtering, at the price of human review; whether that price is worth paying is characterised as a
region of hypothetical cost ratios, not asserted.

## 2. Architecture

```mermaid
flowchart LR
  R[Requirement<br/>Javadoc] --> F
  A[Assertion<br/>expected / actual] --> F
  G[CFG + Semantic Oracle<br/>Evidence Graph SOEG] --> F
  E[Execution on version<br/>under test, coverage] --> F
  F[Evidence channels<br/>text · graph · execution] --> P[Calibrated probability<br/>p VALID]
  P --> D{Decision rule<br/>thresholds · costs}
  D -->|confident valid| ACC[ACCEPT]
  D -->|confident invalid| REJ[REJECT]
  D -->|valid but red| BUG[BUG_FINDING]
  D -->|uncertain| HR[HUMAN_REVIEW]
```

Components: `java-analyzer/` (tree-sitter CFG, type-aware focal resolution, SOEG, sandboxed JDK 8 execution, JaCoCo),
`decision-engine/` (features, verifiers, calibration, typed decisions, FastAPI), `backend/` + `frontend/`
(Node/Express + React/Cytoscape platform), `campaign/` (pre-registrations, frozen models, every experiment of the
consolidation campaign).

## 3. Research contributions

* **C1 — Verification separated from decision.** The semantic verdict (VALID/INVALID/UNKNOWN) is computed apart from the
  action, so the same verifier serves different cost regimes.
* **C2 — Probabilistic verification with abstention.** Calibrated probabilities, matched-coverage evaluation, class-specific
  operating points.
* **C3 — Cost-sensitive conditional decision analysis.** J = c_FA·N_FA + c_FR·N_FR + c_HR·N_HR; closed-form break-even
  boundaries and bootstrap probability-of-advantage maps.
* **C4 — Preservation of bug-revealing tests.** Valid oracles that fail on the buggy version are kept (100 % on E5) instead
  of being discarded by pass/fail filtering.
* **C5 — Cross-project confirmatory validation** on a corpus built and pre-registered after the models were frozen.
* **C6 — Datasets, adapters and reproducibility**: GO-D4J, external adapters, notebooks, raw predictions.

## 4. Main verified results (E5 confirmatory corpus, frozen models, nothing tuned on E5)

| Configuration | FAR@0.40 ↓ | FAR at operating point | FRR | Review rate | Bug-revealing kept | AURC ↓ | MCC (full coverage) |
|---|---|---|---|---|---|---|---|
| Pass/fail filtering | — | 0.202 | 0.430 | 0 | 0 % | — | 0.369 |
| Concatenated verifier (original) | 0.045 | 0.000 | 0.000 | 0.957 | 100 % | **0.134** | **0.541** |
| Late-fusion verifier | 0.034 | 0.011 | 0.008 | 0.900 | 98 % | 0.178 | 0.417 |
| Semantic-evidence verifier | **0.022** | 0.034 | 0.000 | 0.705 | 100 % | 0.176 | 0.494 |

* Versus pass/fail, the semantic-evidence verifier lowers FAR by 0.17 [0.05; 0.27] and FRR by 0.43 [0.32; 0.55]
  (bug-cluster bootstrap, Holm-adjusted p ≤ 0.004).
* It is **cheaper than pass/fail iff 15·c_FA + 52·c_FR > 148·c_HR** (hypothetical costs). It is *not* cheaper when
  review is expensive relative to errors (e.g. c_FA = 2, c_FR = 1: ΔJ = +0.32 per oracle [0.14; 0.52]).
* Between GraphOracle-AI configurations nothing is conclusive on E5: FAR@0.40 −0.022 [−0.071; 0.030] versus the original;
  the original has the **lower** AURC. On the development corpus the semantic-evidence verifier is better in all five
  seeds (AURC d_z = −1.96). Neither configuration dominates; both are kept.
* Genuine LLM-generated oracles (E3, E3b): 1 invalid oracle per population after deduplication — FAR is not estimable;
  these populations show lower false rejection and full preservation of bug-revealing tests.
* Advanced competitors (code encoder, NLI, open-weight LLM judges): see §12 and `campaign/results/EXP-F-01/summary.json`
  for their execution status. No competitor number is reported unless its run is recorded with `backend: hf`.

Full evidence: [`campaign/RESEARCH_EVIDENCE.md`](campaign/RESEARCH_EVIDENCE.md).

## 5. Scope and limitations

Defects4J-style Java libraries only; small number of genuine invalid LLM oracles; development and confirmatory labels
come from differential execution (a pass on the fixed version is not proof of full semantic correctness); E5 labels
were opened for the GraphOracle-AI configurations before the competitor protocol was frozen; costs are hypothetical;
the graph channel gives no measurable gain on its own (oracles of the same method share the same CFG).
See [`campaign/LIMITATIONS.md`](campaign/LIMITATIONS.md).

## 6. Datasets

| Population | Role | Size | Labels | Redistributed |
|---|---|---|---|---|
| GO-D4J Lang | development | 803 oracles, 41 bugs | differential execution | yes |
| GO-D4J Math | external (same schema) | 49 | differential execution | yes |
| E1 GitBug-Java | external, valid only | see `datasets/README.md` | developer tests | yes (adapter output) |
| E2 Molinelli et al. (ASE 2025) | external, constructed | — | constructed | **no** (no licence) — adapter only |
| E3 / E3b genuine LLM | genuine generation (Lang, Math) | 105 / 94 | differential execution | yes |
| E4 challenge | constructed from E1 | 606 | constructed | yes |
| E5 Cli/Csv/Codec | **confirmatory, pre-registered** | 210 (89 invalid) | differential execution | yes |
| E6 open-weight generation | pre-registered, **not executed** | 102 prompts × 3 models | — | — |

## 7. External adapters

`datasets/adapters/` — Defects4J builder (`experiments/build_dataset.py`), Molinelli ASE 2025 adapter, GitBug-Java adapter
(assertion vs. method granularity, AssertJ/JUnit 5 normalisation). Schema mapping and provenance are documented in each
adapter's README; licences in [`datasets/README.md`](datasets/README.md).

## 8. Installation

```bash
git clone <REPOSITORY_URL> graphoracle-ai && cd graphoracle-ai
python3 -m pip install -r requirements.txt          # CPU; exact versions: requirements.lock
make test                                           # unit and regression tests
```
JDK 8 and Defects4J are needed only to rebuild datasets (`scripts/fetch_third_party.sh`, `make dataset`).

## 9. Docker

```bash
docker compose up --build        # PostgreSQL + decision engine (FastAPI) + Node API + React platform
# platform: http://localhost:5173   API: http://localhost:4000   engine: http://localhost:8000/docs
```

## 10. Quick start

```python
from goengine import models as M
m = M.ProbModel.load("models/tier1_b7_full.pkl")           # original verifier
p = m.predict_proba([instance])                              # instance: one record of datasets/processed_e5/*/*.json
```
Or open the platform and load the stored demo snapshot (no backend needed: `frontend/public/demo/`).

## 11. Experiments and reproduction

```bash
make reproduce-final     # cost analysis, benchmark harness, genuine-oracle analysis, figures (CPU, ~15 min)
make notebooks           # executes every CPU notebook from a clean kernel
```
Pre-registrations: `campaign/preregistration/`. Frozen models and checksums: `campaign/models/FROZEN*.json`.
Experiment log: `campaign/EXPERIMENT_LOG.csv`.

## 12. Google Colab notebooks

Links are **placeholders until the repository is published**; run `python scripts/set_colab_links.py OWNER REPO REVISION`
after publication to replace them, then open each link to verify it.

| Notebook | Purpose | CPU/GPU | Input | Output | Execution status | Open in Colab |
|---|---|---|---|---|---|---|
| 01 | Dataset collection | CPU | Defects4J manifests | datasets/processed | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/OWNER/REPOSITORY/blob/REVISION/notebooks/01_dataset_collection.ipynb) |
| 02 | Bug reproduction and ground truth | CPU (+JDK 8 to rebuild) | GO-D4J | labels, inclusion log | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/OWNER/REPOSITORY/blob/REVISION/notebooks/02_bug_reproduction_and_ground_truth.ipynb) |
| 03 | CFG and semantic graph extraction | CPU | GO-D4J | features | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/OWNER/REPOSITORY/blob/REVISION/notebooks/03_cfg_and_semantic_graph_extraction.ipynb) |
| 04 | Baseline training | CPU | GO-D4J | models/ | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/OWNER/REPOSITORY/blob/REVISION/notebooks/04_baseline_training.ipynb) |
| 05 | Comparative evaluation | CPU | GO-D4J | results/ | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/OWNER/REPOSITORY/blob/REVISION/notebooks/05_comparative_evaluation.ipynb) |
| 06 | Ablation and statistics | CPU | results/ | tables | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/OWNER/REPOSITORY/blob/REVISION/notebooks/06_ablation_and_statistical_analysis.ipynb) |
| 07 | External validation and adapters | CPU | E1, E2, Math | results/external_validation | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/OWNER/REPOSITORY/blob/REVISION/notebooks/07_external_validation_and_adapters.ipynb) |
| 08 | Interactive demonstration | CPU | frozen models | screens | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/OWNER/REPOSITORY/blob/REVISION/notebooks/08_interactive_demonstration.ipynb) |
| 09 | Semantic encoder channel | GPU (T4) | GO-D4J | campaign/results/EXP-COLAB-01 | **prepared, not executed** | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/OWNER/REPOSITORY/blob/REVISION/notebooks/09_semantic_encoder_colab.ipynb) |
| 10 | Open-weight LLM generation (E6) | GPU ≥ 22 GB + CPU | 102 prompts × 3 = 306 classes | results/genuine_llm_generation | **prepared, not executed** | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/OWNER/REPOSITORY/blob/REVISION/notebooks/10_open_weight_llm_generation_colab.ipynb) |
| 11 | Advanced competitors B5–B7 | GPU | GO-D4J, E5 | results/advanced_comparisons | **prepared, not executed** | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/OWNER/REPOSITORY/blob/REVISION/notebooks/11_advanced_llm_judges.ipynb) |
| 12 | Genuine invalid-oracle analysis | CPU | E3, E3b (E6) | results/genuine_llm_generation/analysis | executed (E3/E3b) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/OWNER/REPOSITORY/blob/REVISION/notebooks/12_genuine_invalid_oracle_analysis.ipynb) |
| 13 | Cost-sensitive conditional advantage | CPU | E5 predictions | results/statistical_analysis | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/OWNER/REPOSITORY/blob/REVISION/notebooks/13_cost_sensitive_superiority.ipynb) |
| 14 | Publication figures and tables | CPU | results | results/publication_figures | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/OWNER/REPOSITORY/blob/REVISION/notebooks/14_publication_figures_and_tables.ipynb) |
| 15 | Complete reproducibility pipeline | CPU | repository | checks + results | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/OWNER/REPOSITORY/blob/REVISION/notebooks/15_complete_reproducibility_pipeline.ipynb) |

Exact Colab procedure (single authorised campaign): [`docs/COLAB_EXECUTION.md`](docs/COLAB_EXECUTION.md). Colab outputs are packed with `scripts/export_colab_results.py` and imported (checksums verified) with
`scripts/import_colab_results.py colab_results_*.zip`.

## 13. Trained models

| File | Configuration | Training data | sha256 (prefix) |
|---|---|---|---|
| `models/tier1_b7_full.pkl` | concatenated verifier (original) | GO-D4J Lang | see `campaign/models/` |
| `campaign/models/candidate_F_simplex.pkl` | late-fusion verifier | GO-D4J Lang | `FROZEN.json` |
| `campaign/models/candidate_S3_text_soeg_exec.pkl` | semantic-evidence verifier | GO-D4J Lang | `FROZEN_S3.json` |

Pickles are scikit-learn objects: load only files from this repository.

## 14. Citation

See [`CITATION.cff`](CITATION.cff). Manuscript under submission to IEEE Access.

## 15. Authors

Meryem Bensaid (IPSS, Mohammed V University in Rabat) · Badr El Khalyly (Faculty of Sciences Ben M'Sik, Hassan II
University of Casablanca) · Younesse Ouahbi (Mohammadia School of Engineers, Mohammed V University) · Kamal Najem,
Moulay Lekbir Tahiri Alaoui, Meryem Ennakri (SMARTiLab, EMSI Rabat) · Chaymae Talbi (IPSS, Mohammed V University).
Affiliations and the corresponding author are **pending confirmation by each author**; contribution statements (CRediT)
will be added once confirmed.

## 16. Licence and data availability

Code: MIT. GO-D4J and derived populations: built from Defects4J (MIT) projects under Apache-2.0. The Molinelli et al.
dataset is not redistributed (no licence); the adapter recreates it from the authors' release.

## 17. Research artifact status

| Item | Status |
|---|---|
| CPU experiments, notebooks 01–08, 12–15 | executed, outputs committed |
| Notebooks 09–11 (encoder, E6 generation, judges) | prepared and validated (syntax, drivers, export round trip); **not executed** |
| Submission status | **NOT READY — essential evidence missing** until the Colab campaign is imported (rule in `campaign/SUBMISSION_READINESS.md`) |
| Public repository / release / DOI | **not published** (requires the authors' authorisation) |
| Colab links | placeholders (see §12) |

## Integrity notes

The local engine is inspired by typed decision models such as TypeSafe's Jev; it shares no code, weights, data or
interface with Jev and makes no claim about it. Genuine LLM oracles of E3/E3b were generated by Claude Opus 5.5 (k = 1;
Defects4J is likely in its training data). No result is ever produced by a mock backend.
