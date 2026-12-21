# Advanced competitors — focused dossier (final campaign, 2026-12-21)

Scope: methods closest to **oracle verification** — deciding whether a given assertion encodes intended behaviour —
as opposed to oracle **generation** (producing an assertion). A generator can be turned into a verifier only by
comparing its own output with the given assertion or by re-ranking candidates; that is a different task, so no
generation method is reported as a directly equivalent verification competitor. References were checked against the
publisher record (Crossref/ACL Anthology) or arXiv on 2026-12-21.

| # | Method (reference) | Year, venue | Problem actually addressed | Implementation | Dataset compatibility with GO-D4J/E5 | Model requirements | Metrics in the source | Reproduction here | Cost |
|---|---|---|---|---|---|---|---|---|---|
| 1 | LLM oracle **classification** — Konstantinou et al. [`konstantinou2024actual`] | 2024, arXiv (study) | Do LLMs judge the correctness of given oracles? Finds < 50 % accuracy and a tendency to follow the actual (possibly buggy) code | Replication package (prompts) | Direct: same input (test prefix, method, assertion) | Hosted/open LLMs | accuracy | **Closest competitor**; reproduced as B7 with open-weight models and a fixed prompt | GPU, ~1–3 s/oracle |
| 2 | CodeJudge — Tong & Zhang | 2024, EMNLP (10.18653/v1/2024.emnlp-main.1118) | LLM-as-a-Judge of **code** semantic correctness without tests | GitHub (VichyTong/CodeJudge) | Indirect: judges code, not oracles; its "analyse then summarise" prompting informs B7's structured verdict | 7–8B instruct LLM or API | accuracy, correlation | Design idea adopted (structured verdict, slow-thinking not used to keep latency bounded) | GPU |
| 3 | LLM-as-a-Judge (MT-Bench) — Zheng et al. | 2023, NeurIPS (10.52202/075280-2020) | General LLM judging, biases | Open | Paradigm only | LLM | agreement | Paradigm reference for B7 | — |
| 4 | TOGA — Dinella et al. [`dinella2022toga`] | 2022, ICSE | Oracle **generation**: exceptional-oracle classifier + assertion ranking (CodeBERT) | GitHub | Generation; its ranker scores candidates it generates, not an external assertion | fine-tuned CodeBERT | accuracy, bugs found | Not a verification competitor; its encoder family is covered by B5 | GPU |
| 5 | TOGLL — Hossain & Dwyer [`hossain2025togll`] | 2025, ICSE | Oracle **generation** with fine-tuned LLMs | GitHub | Generation | fine-tuned 7B-class LLMs | correctness, strength | Out of scope (generation); used for related work | GPU |
| 6 | Molinelli et al. [`molinelli2025unbiased`] | 2025, ASE | Unbiased evaluation of LLM-**generated** oracles | Dataset | Used as external population E2 via adapter (constructed labels, not redistributed) | — | mutation score | Data source, not a competitor | — |
| 7 | CodeBERT — Feng et al. | 2020, Findings EMNLP (10.18653/v1/2020.findings-emnlp.139) | Bimodal code/NL encoder | HF `microsoft/codebert-base` (MIT) | Any text pair | 125 M params | task-dependent | B5 secondary encoder | T4: minutes |
| 8 | UniXcoder — Guo et al. | 2022, ACL (10.18653/v1/2022.acl-long.499) | Unified cross-modal code representation | HF `microsoft/unixcoder-base` (Apache-2.0) | Any text pair | 125 M params | task-dependent | **B5 primary** | T4: minutes |
| 9 | CodeT5+ — Wang et al. | 2023, EMNLP (10.18653/v1/2023.emnlp-main.68) | Encoder–decoder code LLM family | HF (BSD-3) | Embedding variant usable | 110 M–16 B | — | Optional alternative in notebook 09 (not in the frozen B5 set) | — |
| 10 | NLI cross-encoder (DeBERTa-v3) — He et al. (DeBERTa) | 2021, ICLR | Textual entailment | HF `cross-encoder/nli-deberta-v3-base` (Apache-2.0) | Requirement (premise) vs verbalised assertion (hypothesis) | 184 M params | accuracy | **B6**, zero-shot | CPU feasible |
| 11 | Qwen2.5-Coder / DeepSeek-Coder / Granite-Code | 2024 tech reports | Open-weight code LLMs | HF (Apache-2.0 / DeepSeek licence / Apache-2.0) | Judge backbone | 7–8 B, 4-bit ≈ 6 GB VRAM | — | **B7** backbones; also E6 generators | L4: ≈ 1–2 s/oracle |
| 12 | Jdoctor / @tComment [`blasi2018jdoctor`, `tan2012tcomment`] | 2018 ISSTA / 2012 ICST | Specifications from comments; comment–code inconsistency | Research prototypes (Java) | Partial: rules for null/exception/boolean clauses; our SOEG reimplements the clause types it can read | none | precision/recall | Not reproduced as a separate system (old toolchains); clause logic covered by SOEG features | CPU |
| 13 | Checked coverage / OASIS / mutation [`schuler2011checked`, `jahangirova2016oasis`, `jia2011mutation`] | 2011–2016 | Oracle **adequacy** (strength), not validity | Tools | Strength ≠ correctness | none | kill/coverage | B2 (coverage); mutation on GO-D4J only (site-selection pathology documented) | CPU, minutes/bug |
| 14 | Selective classification / conformal risk control [`geifman2017selective`] | 2017, NeurIPS | Abstention with risk control | — | Decision layer | — | risk–coverage | Used inside GraphOracle-AI; matched-coverage endpoint | — |
| 15 | Calibration of code LMs — Spiess et al. [`spiess2025calibration`] | 2025, ICSE | Are code-LM confidences calibrated? | — | Motivates ECE/Brier reporting for B5–B7 | — | ECE | Metric protocol | — |

**Recent preprints read but not used as competitors** (arXiv, July 2026, not peer reviewed): a systematic review
classifying LLM-based oracles by source of authority (2607.05031) and a user study showing that programmers are poor
and over-confident judges of LLM-generated assertions (2607.08885). They are cited only as motivation for the human
review channel, flagged as preprints.

**Selected manageable subset (frozen in `campaign/preregistration/F_advanced_benchmark.md`):** B5 = UniXcoder
(frozen head; fine-tuned head), B6 = DeBERTa-v3 NLI zero-shot, B7 = three open-weight judges (Qwen2.5-Coder-7B primary).
No QLoRA/PEFT: 803 development oracles do not justify it.

**Execution status.** B5–B7 code is complete (`experiments/advanced/`), unit-tested on parsing/bookkeeping, and
not executed: the build environment's proxy refuses huggingface.co (HTTP 403). No competitor number appears in the
paper until the notebooks have run and their `RUN_INFO.json` shows `backend: hf` and a non-debug run.
