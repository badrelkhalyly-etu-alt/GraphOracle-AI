# GraphOracle-AI

**Beyond pass/fail filtering: uncertainty-aware verification of test oracles for AI-assisted software testing.**

![status](https://img.shields.io/badge/artifact-research%20prototype-blue) ![python](https://img.shields.io/badge/python-3.10%E2%80%933.13-informational) ![license](https://img.shields.io/badge/license-MIT-green)

**Repository:** [https://github.com/badrelkhalyly-etu-alt/GraphOracle-AI](https://github.com/badrelkhalyly-etu-alt/GraphOracle-AI)

**Open in Colab:** [01 Dataset](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/041d5801412a997548d205124502ad26462b22d9/notebooks/01_dataset_collection.ipynb) ·
[05 Comparative evaluation](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/041d5801412a997548d205124502ad26462b22d9/notebooks/05_comparative_evaluation.ipynb) ·
[13 Confirmatory benchmark](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/041d5801412a997548d205124502ad26462b22d9/notebooks/13_cost_sensitive_superiority.ipynb) ·
[15 Reproducibility pipeline](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/041d5801412a997548d205124502ad26462b22d9/notebooks/15_complete_reproducibility_pipeline.ipynb) ·
[all notebooks](#12-google-colab-notebooks)

## 1. Abstract

LLM-based test generators produce assertions (test *oracles*) that may encode the behaviour of the code as written
instead of the intended behaviour. Pass/fail filtering accepts wrong oracles that agree with a bug and discards the
failing tests that are the only evidence of one. GraphOracle-AI verifies each oracle **independently of the generator**
from the requirement (Javadoc), the assertion, an assertion-level Semantic Oracle Evidence Graph and the execution
outcome, returns a calibrated probability that the oracle is valid, and maps it to `ACCEPT`, `REJECT`, `BUG_FINDING` or
`HUMAN_REVIEW` under an explicit cost model. Frozen on a development corpus (Apache Commons Lang), it was evaluated once
on two pre-registered corpora from six projects never used for development, against filtering baselines, a pretrained
code encoder, an entailment verifier and an open-weight LLM judge.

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

* **C1 — Verdict separated from action**: a failing but correct oracle is kept as a bug finding instead of being discarded.
* **C2 — Probabilistic verification with abstention** over requirement, assertion, assertion-level semantic evidence and execution.
* **C3 — Cost-sensitive decision analysis**: J = c_FA·N_FA + c_FR·N_FR + c_HR·N_HR, closed-form break-even conditions.
* **C4 — Two independent confirmatory corpora** showing lower false acceptance and false rejection than pass/fail,
  coverage- and mutation-based filtering, with every bug-revealing oracle preserved.
* **C5 — Controlled comparison with pretrained and LLM-based verifiers** (identical information, development thresholds,
  pre-registered superiority margins), negative and inconclusive results included.
* **C6 — Open datasets, adapters, frozen models, raw predictions, notebooks.**

## 4. Main verified results (frozen models, scored once)

Corpus I = Commons CLI, CSV, Codec (210 oracles, 89 invalid, 52 bug-revealing). Corpus II = Gson, Jackson-Core,
Commons Compress (231 oracles, 83 invalid, 51 bug-revealing; projects never used before). SEV = recommended
semantic-evidence verifier.

| Method | FAR (I / II) | FRR (I / II) | Review (I / II) | Bug-revealing kept | FAR@0.40 (I / II) | AURC (I / II) |
|---|---|---|---|---|---|---|
| Pass/fail (= coverage, mutation filters) | 0.202 / 0.277 | 0.430 / 0.345 | 0 / 0 | 0 % | — | — |
| Pass/fail + review of failing | 0.202 / 0.277 | 0 / 0 | 0.586 / 0.481 | 100 % | — | — |
| Concatenated verifier | 0.000 / 0.024 | 0 / 0 | 0.957 / 0.758 | 100 % | 0.045 / 0.048 | **0.134 / 0.155** |
| **Semantic-evidence verifier (SEV)** | 0.034 / 0.048 | **0 / 0** | **0.705 / 0.671** | **100 %** | **0.022 / 0.012** | 0.176 / 0.190 |
| UniXcoder + head | 0.011 / 0.000 | 0.041 / 0.054 | 0.829 / 0.900 | 98 % / 92 % | 0.056 / 0.036 | 0.320 / 0.466 |
| DeBERTa-v3 NLI | 0 / 0 | 0 / 0 | 1.000 / 1.000 | 100 % | 0.034 / 0.024 | 0.455 / 0.509 |
| LLM judge (Qwen2.5-Coder-1.5B, CPU) | 0.124 / 0.241 | 0.215 / 0.020 | 0.457 / 0.511 | 56 % / 94 % | 0.112 / 0.205 | 0.318 / 0.304 |

* **vs filtering** (both corpora): SEV lowers FAR by 0.17/0.23 and FRR by 0.43/0.35 (bug-cluster bootstrap, Holm p ≤ 0.028)
  and is cheaper iff 15·c_FA + 52·c_FR > 148·c_HR (I) or 19·c_FA + 51·c_FR > 155·c_HR (II) — i.e. when an error costs
  more than ≈ 2.2 reviews. Costs are hypothetical.
* **vs pretrained competitors**: SEV needs significantly less review than UniXcoder and NLI on both corpora and ranks
  oracles better at lower cost on corpus II; vs the LLM judge it has lower FRR, cost, AURC and higher MCC on corpus I
  (the judge discards 44 % of bug-revealing oracles) and a lower FAR on corpus II that is not significant after Holm.
  FAR at matched coverage 0.40 is **not** significantly better than any competitor.
* **Negative results kept**: a requirement–assertion NLI channel (RAC) and a cost-aware Bayes rule improved development
  results but did not replicate on corpus II and are not part of the recommended configuration; genuine invalid
  LLM-generated oracles were too rare (1 per population) to estimate false acceptance.
* Full matrix: [`campaign/SUPERIORITY_MATRIX.csv`](campaign/SUPERIORITY_MATRIX.csv); evidence: `campaign/results/BENCH-e5`, `BENCH-e7`.

## 5. Scope and limitations

Defects4J Java libraries with Javadoc; invalid oracles of the confirmatory corpora are derived from developer assertions;
labels from differential execution; 67–71 % of oracles go to review; oracles that copy the buggy output are detected at
chance level; fine-tuned encoders and 7B judges not executed (GPU). See [`campaign/LIMITATIONS.md`](campaign/LIMITATIONS.md).

## 6. Datasets

See [`docs/cards/DATASET_CARD.md`](docs/cards/DATASET_CARD.md) and [`datasets/README.md`](datasets/README.md).

## 7. External adapters

`datasets/adapters/` — Defects4J builder (`experiments/build_dataset.py`), Molinelli ASE 2025 adapter, GitBug-Java adapter
(assertion vs. method granularity, AssertJ/JUnit 5 normalisation). Schema mapping and provenance are documented in each
adapter's README; licences in [`datasets/README.md`](datasets/README.md).

## 8. Installation

```bash
git clone https://github.com/badrelkhalyly-etu-alt/GraphOracle-AI.git graphoracle-ai && cd graphoracle-ai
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
import pickle  # recommended semantic-evidence verifier (frozen)
m = pickle.load(open("campaign/models/candidate_S3_text_soeg_exec.pkl", "rb"))
p = m.predict_proba([instance])  # instance: one record of datasets/processed_e7/*/*.json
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

Links open the notebooks at the published commit `041d5801412a997548d205124502ad26462b22d9` (immutable). "executed" means the notebook was run end to end
(01–08, 12–15 on CPU with stored outputs; 09 on a Colab T4, results in `campaign/results/EXP-COLAB-01/`); "prepared, not executed" means it has never been run and no result is
claimed from it. Notebooks 09–11 clone the code at commit `14b9fe4` (same code; only notebook parameters and this
README changed afterwards).

| Notebook | Purpose | CPU/GPU | Input | Output | Execution status | Open in Colab |
|---|---|---|---|---|---|---|
| 01 | Dataset collection | CPU | Defects4J manifests | datasets/processed | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/041d5801412a997548d205124502ad26462b22d9/notebooks/01_dataset_collection.ipynb) |
| 02 | Bug reproduction and ground truth | CPU (+JDK 8 to rebuild) | GO-D4J | labels, inclusion log | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/041d5801412a997548d205124502ad26462b22d9/notebooks/02_bug_reproduction_and_ground_truth.ipynb) |
| 03 | CFG and semantic graph extraction | CPU | GO-D4J | features | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/041d5801412a997548d205124502ad26462b22d9/notebooks/03_cfg_and_semantic_graph_extraction.ipynb) |
| 04 | Baseline training | CPU | GO-D4J | models/ | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/041d5801412a997548d205124502ad26462b22d9/notebooks/04_baseline_training.ipynb) |
| 05 | Comparative evaluation | CPU | GO-D4J | results/ | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/041d5801412a997548d205124502ad26462b22d9/notebooks/05_comparative_evaluation.ipynb) |
| 06 | Ablation and statistics | CPU | results/ | tables | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/041d5801412a997548d205124502ad26462b22d9/notebooks/06_ablation_and_statistical_analysis.ipynb) |
| 07 | External validation and adapters | CPU | GitBug-Java, Molinelli, Math | results/external_validation | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/041d5801412a997548d205124502ad26462b22d9/notebooks/07_external_validation_and_adapters.ipynb) |
| 08 | Interactive demonstration | CPU | frozen models | screens | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/041d5801412a997548d205124502ad26462b22d9/notebooks/08_interactive_demonstration.ipynb) |
| 09 | Semantic encoder channel | GPU (T4) | GO-D4J | campaign/results/EXP-COLAB-01 | **executed on Colab T4 (2026-12-22)**, results imported | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/041d5801412a997548d205124502ad26462b22d9/notebooks/09_semantic_encoder_colab.ipynb) |
| 10 | Open-weight LLM test generation | GPU ≥ 22 GB + CPU | 102 prompts × 3 = 306 classes | results/genuine_llm_generation | **prepared, not executed** | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/041d5801412a997548d205124502ad26462b22d9/notebooks/10_open_weight_llm_generation_colab.ipynb) |
| 11 | Advanced competitors (fine-tuned encoder, 7B judges) | GPU | GO-D4J, corpora I/II | results/advanced_comparisons | **prepared, not executed** (CPU competitors run locally, see §4) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/041d5801412a997548d205124502ad26462b22d9/notebooks/11_advanced_llm_judges.ipynb) |
| 12 | Genuine invalid-oracle analysis | CPU | LLM-generated Lang/Math oracles | results/genuine_llm_generation/analysis | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/041d5801412a997548d205124502ad26462b22d9/notebooks/12_genuine_invalid_oracle_analysis.ipynb) |
| 13 | Confirmatory benchmark and cost analysis | CPU | frozen predictions, both corpora | results/statistical_analysis | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/041d5801412a997548d205124502ad26462b22d9/notebooks/13_cost_sensitive_superiority.ipynb) |
| 14 | Publication figures and tables | CPU | results | results/publication_figures | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/041d5801412a997548d205124502ad26462b22d9/notebooks/14_publication_figures_and_tables.ipynb) |
| 15 | Complete reproducibility pipeline | CPU | repository | checks + results | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/041d5801412a997548d205124502ad26462b22d9/notebooks/15_complete_reproducibility_pipeline.ipynb) |

Exact Colab procedure (single authorised campaign): [`docs/COLAB_EXECUTION.md`](docs/COLAB_EXECUTION.md). Colab outputs are packed with `scripts/export_colab_results.py` and imported (checksums verified) with
`scripts/import_colab_results.py colab_results_*.zip`.

## 13. Trained models

See [`docs/cards/MODEL_CARD.md`](docs/cards/MODEL_CARD.md). Recommended: `campaign/models/candidate_S3_text_soeg_exec.pkl`
(checksum in `campaign/models/FROZEN_S3.json`). Pickles are scikit-learn objects: load only files from this repository.

## 14. Citation

See [`CITATION.cff`](CITATION.cff). An associated article is under review; its reference will be added on publication.

## 15. Authors

Meryem Bensaid (IPSS, Mohammed V University in Rabat) · Badr El Khalyly (Faculty of Sciences Ben M'Sik, Hassan II
University of Casablanca) · Younesse Ouahbi (Mohammadia School of Engineers, Mohammed V University) · Kamal Najem,
Moulay Lekbir Tahiri Alaoui, Meryem Ennakri (SMARTiLab, EMSI Rabat) · Chaymae Talbi (IPSS, Mohammed V University).

## 16. Licence and data availability

Code: MIT. GO-D4J and derived populations are built from Defects4J (MIT) projects under Apache-2.0. The Molinelli et al.
dataset is not redistributed (no licence); the adapter recreates it from the authors' release.

## 17. Research artifact status

| Item | Status |
|---|---|
| CPU experiments; notebooks 01–08, 12–15 | executed |
| Pretrained competitors (UniXcoder head, DeBERTa NLI, Qwen2.5-Coder-1.5B judge) | executed on CPU, pinned revisions |
| Notebook 09 (frozen semantic encoders, development corpus) | executed on Colab T4; no gain over the text channel (AURC 0.165–0.195 vs 0.146) |
| Notebooks 10–11 (open-weight generation, GPU competitors) | prepared and validated; **not executed** |
| Pre-registrations and freeze points | `campaign/preregistration/`, git tags |

## Integrity notes

The local engine is inspired by typed decision models such as TypeSafe's Jev; it shares no code, weights, data or
interface with Jev and makes no claim about it. One population of LLM-generated oracles was generated by Claude Opus 5.5
(one completion per prompt; Defects4J is likely in its training data). No result is produced by a mock backend.
Internal population identifiers used in logs and pre-registrations are mapped in `docs/cards/DATASET_CARD.md`.
