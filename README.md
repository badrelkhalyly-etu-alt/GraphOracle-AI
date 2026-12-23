# GraphOracle-AI

**Beyond pass/fail filtering: uncertainty-aware verification of test oracles for AI-assisted software testing.**

![status](https://img.shields.io/badge/artifact-research%20prototype-blue) ![python](https://img.shields.io/badge/python-3.10%E2%80%933.13-informational) ![license](https://img.shields.io/badge/license-MIT-green)

**Repository:** [https://github.com/badrelkhalyly-etu-alt/GraphOracle-AI](https://github.com/badrelkhalyly-etu-alt/GraphOracle-AI)

**Open in Colab:** [01 Dataset](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/01_dataset_collection.ipynb) ·
[05 Comparative evaluation](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/05_comparative_evaluation.ipynb) ·
[13 Confirmatory benchmark](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/13_cost_sensitive_superiority.ipynb) ·
[15 Reproducibility pipeline](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/15_complete_reproducibility_pipeline.ipynb) · [16 UniXcoder confirmatory comparison](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/16_unixcoder_confirmatory_comparison.ipynb) ·
[all notebooks](#12-google-colab-notebooks)

## 1. Abstract

LLM-generated unit tests often contain assertions (test *oracles*) that encode the behaviour of the code as written
rather than the intended behaviour. Pass/fail filtering keeps wrong oracles that agree with a defect and discards correct
oracles that expose it. **GraphOracle-AI** verifies each oracle independently of its generator by fusing the requirement
(Javadoc), the assertion, an assertion-level Semantic Oracle Evidence Graph and the execution outcome into a calibrated
probability of validity, and separates this verdict from the action: `ACCEPT`, `REJECT`, `BUG_FINDING` (keep the failing
test as evidence of a defect) or `HUMAN_REVIEW`. Frozen on 803 Defects4J oracles of Apache Commons Lang, it was evaluated
on pre-registered execution-grounded benchmarks from six other Java projects and compared with filtering, pretrained code
encoders, an entailment verifier and four open-weight LLM judges.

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

* **C1 — Oracle validity separated from test outcome**: a correct oracle that fails on defective code is kept as a bug finding instead of being discarded.
* **C2 — Multi-level evidence integration**: requirement, assertion, assertion-level Semantic Oracle Evidence Graph and differential execution fused into one calibrated probability.
* **C3 — Uncertainty-aware decisions**: class-specific acceptance and rejection thresholds; abstention to human review otherwise.
* **C4 — Bug-revealing tests preserved with fewer unsafe acceptances**: −17 to −23 points of false acceptance, −35 to −43 points of false rejection versus pass/fail filtering; 103 of 103 bug-revealing oracles kept.
* **C5 — Explicit cost theory**: J = c_FA·N_FA + c_FR·N_FR + c_HR·N_HR with closed-form break-even inequalities instantiated on the benchmarks.
* **C6 — Comparative characterisation against advanced competitors**: filters, frozen and fine-tuned UniXcoder, DeBERTa NLI, four open-weight LLM judges, and oracles written by open-weight LLMs.
* **C7 — Reproducible open framework**: benchmarks, adapters, frozen models, raw predictions, pre-registrations, 16 notebooks.

## 4. Main verified results (frozen models, scored once)

**Commons cross-project benchmark** (Apache Commons CLI, CSV, Codec; 210 oracles, 89 invalid, 52 bug-revealing) and
**unseen-ecosystem validation** (Gson, Jackson-Core, Commons Compress; 231 oracles, 83 invalid, 51 bug-revealing).
SEV = recommended semantic-evidence configuration. Values: Commons / unseen ecosystem.

| Method | FAR | FRR | Review | Bug-revealing kept | FAR@0.40 | AURC | MCC |
|---|---|---|---|---|---|---|---|
| Pass/fail (= coverage, mutation filters) | 0.202 / 0.277 | 0.430 / 0.345 | 0 / 0 | 0 % / 0 % | — | — | 0.369 / 0.363 |
| **GraphOracle-AI (SEV)** | **0.034 / 0.048** | **0 / 0** | 0.705 / 0.671 | **100 % / 100 %** | **0.022 / 0.012** | 0.176 / 0.190 | **0.494 / 0.420** |
| UniXcoder + head | 0.011 / 0.000 | 0.041 / 0.054 | 0.829 / 0.900 | 98 % / 92 % | 0.056 / 0.036 | 0.320 / 0.466 | 0.276 / 0.114 |
| UniXcoder fine-tuned | 0.000 / 0.024 | 0.008 / 0 | 0.571 / 0.857 | 100 % / 100 % | 0.000 / 0.060 | 0.083 / 0.238 | 0.594 / 0.426 |
| DeBERTa-v3 NLI | 0 / 0 | 0 / 0 | 1.000 / 1.000 | 100 % / 100 % | 0.034 / 0.024 | 0.455 / 0.509 | 0.043 / 0.234 |
| Qwen2.5-Coder-7B judge | 0 / 0 | 0 / 0 | 1.000 / 1.000 | 100 % / 100 % | 0.000 / 0.000 | 0.530 / 0.672 | 0.270 / 0.080 |
| DeepSeek-Coder-6.7B judge | 0.236 / 0.253 | 0.041 / 0 | 0.505 / 0.597 | 94 % / 100 % | 0.213 / 0.241 | 0.283 / 0.318 | 0.326 / 0.249 |
| Granite-8B-Code judge | 0.011 / 0.048 | 0 / 0 | 0.933 / 0.874 | 100 % / 100 % | 0.011 / 0.048 | 0.475 / 0.368 | 0.159 / 0.297 |

* **vs filtering** (both benchmarks): false acceptances −16.9 / −22.9 percentage points, false rejections −43.0 / −34.5
  points (bug-cluster bootstrap, Holm p ≤ 0.028); all 103 bug-revealing tests kept, 13–14 % reported automatically as bug
  findings. Cheaper than filtering iff 15·c_FA + 52·c_FR > 148·c_HR (Commons) or 19·c_FA + 51·c_FR > 155·c_HR — i.e. when
  an error costs more than ≈ 2.2 reviews.
* **vs 7–8B LLM judges** (Commons benchmark): significantly better AURC, MCC and cost against all three; against
  DeepSeek-Coder-6.7B also at matched coverage 0.40 (FAR 2.2 % vs 21.3 %, −19.1 points [−29.4; −4.9], Holm p = 0.012).
  On the unseen ecosystem the DeepSeek difference has the same sign and size (−22.9 points) but is not significant (p = 0.17).
* **vs encoders / entailment**: less review than UniXcoder + head and DeBERTa NLI on both benchmarks; better AURC and cost
  on the unseen ecosystem. UniXcoder fine-tuned: no significant difference on the Commons benchmark; on the unseen ecosystem
  SEV needs 18.6 points less review (155 vs 198 of 231 oracles, 43 fewer inspections, Holm p = 0.021), every other endpoint is inconclusive and both keep all
  bug-revealing tests (notebook 16, `campaign/results/UNIXCODER-H2H/`).
* **Oracles written by open-weight LLMs** (notebook 10): 152 of 157 invalid oracles fail on both code versions, so
  pass/fail filtering already removes them; GraphOracle-AI's benefit there is the preservation of bug-revealing tests
  (18 of 18 kept, filtering keeps none), at a high review rate; it accepts 12 invalid oracles against 5 for filtering
  (seven of them reported as false bug findings), a difference that is not significant.
* Full matrix: [`campaign/SUPERIORITY_MATRIX.csv`](campaign/SUPERIORITY_MATRIX.csv); evidence: `campaign/results/BENCH-e5`,
  `BENCH-e7`, `EXP-E6-CONF`; statistical report: [`docs/STATISTICAL_EVIDENCE_REPORT.md`](docs/STATISTICAL_EVIDENCE_REPORT.md).

## 5. Scope and limitations

Defects4J Java libraries with Javadoc; invalid oracles of the execution-grounded benchmarks are derived from developer
assertions; labels from differential execution against the developers' fix; 67–71 % of oracles go to review; on
LLM-written oracles filtering is already effective and GraphOracle-AI mainly preserves bug-revealing tests. See
[`campaign/LIMITATIONS.md`](campaign/LIMITATIONS.md).

## 5b. Computational infrastructure

| Workload | Platform | GPU (VRAM) | Duration |
|---|---|---|---|
| Notebook 09 — frozen encoders, entailment probes | Google Colab Pro, High-RAM | Tesla T4 (14.6 GB) | 3 min |
| Notebook 10 — LLM oracle generation (3 models × 102 prompts) | Google Colab Pro | NVIDIA L4 (22 GB) | 3.3 h generation |
| Notebook 11 — fine-tuned UniXcoder + 7–8B judges | Google Colab Pro | A100-SXM4 (80 GB) | 4 min + 47 / 73 / 82 min |
| Notebook 16 — fine-tuned UniXcoder, unseen ecosystem | Google Colab Pro, High-RAM (51 GB) | Tesla T4 (14.6 GB) | 4.3 min |
| GraphOracle-AI, filters, CPU competitors, statistics | CPU workspace | 2 cores, 15 GB RAM | — |

All runs: Python 3.13.18, PyTorch 2.5.1 (CUDA 12.4 build), Transformers 4.46.3; environment, model revisions and
commit recorded in each `RUN_INFO.json`; archives imported after SHA-256 verification.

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

### 11b. SmartBank demonstration (supplementary material)

[`smartbank/`](smartbank/) is a fictional Java 17 / Spring Boot banking application. The frozen SEV is applied to it
end to end; it is the case study of the [supplementary material](supplementary-material/). It is a demonstration,
not a benchmark: no model or threshold is changed, and its results are reported as they are, including the
unfavourable ones.

```bash
cd smartbank
./mvnw test                                   # build + 13 regression tests
java -jar smartbank-app/target/smartbank-app-1.0.0.jar   # application on http://localhost:8080
docker compose --profile tools build graphoracle         # once: engine image (frozen model, SHA-256 checked)
docker compose run --rm graphoracle           # procedure B -> reports/docker/<run-id>
./mvnw -f graphoracle-maven-plugin/pom.xml install && ./mvnw graphoracle:analyze   # procedure A -> reports/maven/<run-id>
```

Each run writes the following into its own timestamped directory:
- the CFG of every focal method (`cfg/*.dot|svg`, `goanalyzer.cfg`, coloured by JaCoCo coverage; inspection only,
  not a SEV input);
- the SOEG of every assertion (`soeg/*.dot|svg`);
- predictions, decisions, an offline viewer and `SHA256SUMS.txt`.

Step-by-step guides: [`smartbank/README.md`](smartbank/README.md), [`smartbank/docs/INSTALL_EN.md`](smartbank/docs/INSTALL_EN.md), [`smartbank/docs/INSTALL_FR.md`](smartbank/docs/INSTALL_FR.md).

## 12. Google Colab notebooks

Links open the notebooks at the published commit `cbc05786c0d00c009d0f59002482f38c542d6d43` (immutable). "executed" means the notebook was run end to end
(01–08, 12–15 on CPU with stored outputs; 09–11 on Google Colab Pro GPUs, results imported with checksums); "prepared, not executed" means it has never been run and no result is
claimed from it. Notebooks 09–11 clone the code at commit `14b9fe4` (same code; only notebook parameters and this
README changed afterwards).

| Notebook | Purpose | CPU/GPU | Input | Output | Execution status | Open in Colab |
|---|---|---|---|---|---|---|
| 01 | Dataset collection | CPU | Defects4J manifests | datasets/processed | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/01_dataset_collection.ipynb) |
| 02 | Bug reproduction and ground truth | CPU (+JDK 8 to rebuild) | GO-D4J | labels, inclusion log | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/02_bug_reproduction_and_ground_truth.ipynb) |
| 03 | CFG and semantic graph extraction | CPU | GO-D4J | features | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/03_cfg_and_semantic_graph_extraction.ipynb) |
| 04 | Baseline training | CPU | GO-D4J | models/ | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/04_baseline_training.ipynb) |
| 05 | Comparative evaluation | CPU | GO-D4J | results/ | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/05_comparative_evaluation.ipynb) |
| 06 | Ablation and statistics | CPU | results/ | tables | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/06_ablation_and_statistical_analysis.ipynb) |
| 07 | External validation and adapters | CPU | GitBug-Java, Molinelli, Math | results/external_validation | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/07_external_validation_and_adapters.ipynb) |
| 08 | Interactive demonstration | CPU | frozen models | screens | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/08_interactive_demonstration.ipynb) |
| 09 | Semantic encoder channel | GPU (T4) | GO-D4J | campaign/results/EXP-COLAB-01 | **executed on Colab T4 (2026-12-22)**, results imported | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/09_semantic_encoder_colab.ipynb) |
| 10 | Open-weight LLM test generation | GPU ≥ 22 GB + CPU | 102 prompts × 3 = 306 classes | results/genuine_llm_generation | **executed on Colab Pro, NVIDIA L4 (2026-12-22)**, results imported | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/10_open_weight_llm_generation_colab.ipynb) |
| 11 | Advanced competitors (fine-tuned encoder, 7B judges) | GPU | GO-D4J, both cross-project benchmarks | results/advanced_comparisons | **executed on Colab Pro, A100 80 GB (2026-12-22)**, results imported (fine-tuned encoder: first benchmark only) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/11_advanced_llm_judges.ipynb) |
| 12 | Genuine invalid-oracle analysis | CPU | LLM-generated Lang/Math oracles | results/genuine_llm_generation/analysis | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/12_genuine_invalid_oracle_analysis.ipynb) |
| 13 | Confirmatory benchmark and cost analysis | CPU | frozen predictions, both corpora | results/statistical_analysis | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/13_cost_sensitive_superiority.ipynb) |
| 14 | Publication figures and tables | CPU | results | results/publication_figures | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/14_publication_figures_and_tables.ipynb) |
| 15 | Complete reproducibility pipeline | CPU | repository | checks + results | executed | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/15_complete_reproducibility_pipeline.ipynb) |
| 16 | Confirmatory comparison: fine-tuned UniXcoder vs frozen GraphOracle-AI | GPU + High-RAM | frozen predictions, both cross-project benchmarks | campaign/results/UNIXCODER-H2H | **executed on Colab Pro, Tesla T4 + High-RAM (2026-12-22)**, results imported | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/badrelkhalyly-etu-alt/GraphOracle-AI/blob/cbc05786c0d00c009d0f59002482f38c542d6d43/notebooks/16_unixcoder_confirmatory_comparison.ipynb) |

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
| Notebooks 09–11 (encoders, open-weight LLM generation, 7–8B judges) | executed on Google Colab Pro (T4, L4, A100); results imported with checksums |
| Pre-registrations and freeze points | `campaign/preregistration/`, git tags |

## Integrity notes

The local engine is inspired by typed decision models such as TypeSafe's Jev; it shares no code, weights, data or
interface with Jev and makes no claim about it. One population of LLM-generated oracles was generated by Claude Opus 5.5
(one completion per prompt; Defects4J is likely in its training data). No result is produced by a mock backend.
Internal population identifiers used in logs and pre-registrations are mapped in `docs/cards/DATASET_CARD.md`.
