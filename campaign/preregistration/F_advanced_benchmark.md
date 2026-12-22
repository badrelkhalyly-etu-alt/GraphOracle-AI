# Pre-registration — final advanced benchmark (written 2026-12-21, before any competitor is scored)

This protocol freezes the comparison of GraphOracle-AI with intelligent competitors. It is binding for notebooks 09, 11
and 12 and for `campaign/experiments/exp_final_benchmark.py`. Changes after a competitor has produced predictions are
recorded as dated amendments and the affected results are labelled exploratory.

## 1. Comparison groups

| Id | Method | Evidence it receives | Training data | Where it runs |
|---|---|---|---|---|
| B1 | Pass/fail filtering | execution outcome on the version under test | none | local |
| B2 | Coverage-based assessment (pass ∧ node coverage ≥ τ) | execution + coverage | τ fitted on GO-D4J Lang | local |
| B3 | Original GraphOracle-AI (concatenated verifier, CV) | requirement, assertion, CFG, execution | GO-D4J Lang (frozen `models/tier1_b7_full.pkl`) | local |
| B4 | Late evidence fusion (LFV) | same as B3 | frozen `campaign/models/candidate_F_simplex.pkl` | local |
| B5 | Pretrained code encoder + head (ENC) | requirement + focal method + assertion text | head trained on GO-D4J Lang, grouped CV | Colab (nb 09) |
| B6 | Semantic entailment verifier (NLI) | requirement (premise) vs. verbalised assertion (hypothesis) | none (zero-shot) | Colab (nb 09) |
| B7 | Open-weight LLM-as-a-Judge (JUDGE) | requirement + focal method source + test method + assertion + execution outcome | none (zero-shot) | Colab (nb 11) |
| B8 | Semantic-evidence verifier (SEV) | requirement, assertion, SOEG, execution | frozen `campaign/models/candidate_S3_text_soeg_exec.pkl` | local |

B2 uses coverage only: mutation scores were not computed for E5 (`GO_MUTANTS=0` at build, to keep the build within
budget); the mutation baseline is reported on GO-D4J only, where its site-selection pathology was documented (S2/S3).

**Evidence parity.** All methods see the same instances, the same requirement (Javadoc of the resolved focal method),
the same assertion and the same execution outcome on the version under test. B5/B6 do not use execution; this is a
property of the method family and is reported, not corrected. B7 receives the *buggy* focal method source, as a
practitioner would (the reference implementation is never shown to any model).

## 2. Models (identifiers fixed; the resolved revision hash is recorded at run time in `RUN_INFO.json`)

* B5: `microsoft/unixcoder-base` (primary) and `microsoft/codebert-base` (secondary). Two variants: frozen mean-pooled
  embeddings + logistic regression (`B5_encoder_frozen_head`); fine-tuned classification head, 3 epochs, lr 2e-5,
  batch 16, max length 512 (`B5_encoder_finetuned`). PEFT/QLoRA is **not** used: 803 development oracles do not justify it.
* B6: `cross-encoder/nli-deberta-v3-base`; p_valid = P(entailment) / (P(entailment) + P(contradiction)).
* B7: `Qwen/Qwen2.5-Coder-7B-Instruct` (primary), `deepseek-ai/deepseek-coder-6.7b-instruct`,
  `ibm-granite/granite-8b-code-instruct-4k`; 4-bit NF4 on a single Colab GPU; greedy decoding (temperature 0),
  max 256 new tokens; prompt `experiments/advanced/judge_prompt.txt` (fixed); required output
  `{"verdict": "VALID"|"INVALID"|"UNSURE", "confidence": <0..1>, "reason": "<≤ 40 words>"}`.
  Raw responses are saved verbatim. A response that does not parse is **not repaired**: it is recorded as
  `UNPARSABLE`, counted, and treated as REVIEW (abstention). p_valid = confidence if VALID, 1 − confidence if INVALID,
  0.5 if UNSURE/UNPARSABLE.

## 3. Decision rules (fixed on development data only)

* Full-coverage view: predict VALID iff p_valid ≥ 0.5 (B1/B2: their own rule).
* Primary endpoint: FAR at matched decision coverage 0.40 (label-free ranking by max(p, 1−p)); denominator = all invalid.
* Operating points: B3/B4 frozen thresholds; B8 class-specific thresholds; B5/B6 threshold selected on GO-D4J grouped
  OOF predictions for joint risk ≤ 0.10, as for B3; B7: ACCEPT if VALID with confidence ≥ c*, REJECT if INVALID with
  confidence ≥ c*, else REVIEW, with c* selected on GO-D4J for the same risk target.
* Review-budget-matched comparison: each probabilistic method sends its b least-confident oracles to review, b = HR of B8.

## 4. Populations and order of evaluation

1. GO-D4J Lang (development, grouped CV) — only population used for fitting/selection.
2. E5 confirmatory (Cli, Csv, Codec; 210 oracles, 89 invalid) — scored once per competitor.
3. Genuine LLM populations E3 (Lang) / E3b (Math) — reported separately; invalid class tiny (FAR not estimable).
4. E6 (when generated; `E6_llm_generation.md`) — scored once by every frozen method; E6-conf split into 36
   non-overlapping and 19 E5-overlapping bugs.
Constructed (E2, E4) populations are never pooled with genuine ones.

## 5. Statistics

Cluster bootstrap by bug (2,000 resamples) for paired differences; Holm correction within each comparison family
(one family = one pair of methods across the six endpoints FAR@0.40, AURC, invalid-F1, MCC, FAR, FRR). Effect sizes:
paired differences with 95 % CIs; seed-level d_z for the development seed study. Inference latency in ms per oracle
(local: CPU, scoring only; Colab: GPU type recorded). All analyses on E5 for B5–B7 are confirmatory for the
*comparison*, but E5 labels have already been inspected for B3/B4/B8 (EXP-S3-05); this is stated in the paper.

## 6. Cost analysis

J = c_FA·N_FA + c_FR·N_FR + c_HR·N_HR with hypothetical costs (c_HR = 1); regions ΔJ < 0 against every executed
competitor, as in EXP-S4-01. Costs are never presented as industrial measurements.

## 7. Status at registration

B1–B4, B8 executable locally. B5–B7 prepared (notebooks 09, 11); not executable in the build environment because
huggingface.co and its CDN are refused by the network proxy (verified 2026-12-21, HTTP 403). Exact remaining
dependency: a machine with access to the Hugging Face Hub (Colab Pro, one T4/L4 GPU, ≈ 2 h for B5–B7 on E5 + dev).

## Amendment A1 (2026-12-21, before any competitor has produced a prediction)

The author offered to allow the Hugging Face Hub in the build environment, which has 2 CPU cores and no GPU. To use
it without departing from the frozen GPU protocol, the following CPU variants are added; they are reported under their
own names and never substituted for the GPU entries:
* B5 frozen head and B6 NLI: unchanged (they are CPU-feasible); the fine-tuned B5 variant stays on Colab.
* `B7_judge_qwen_small_cpu`: `Qwen/Qwen2.5-Coder-1.5B-Instruct`, float32 on CPU, same prompt, greedy decoding,
  256 new tokens; c* selected on a fixed stratified subsample of 200 development oracles (seed 20261221) instead
  of all 803, for runtime. The 7B judges and E6 generation remain on Colab (4-bit loading requires a GPU).

## Amendment A2 (2026-12-22, before any judge prediction is used)

Runtime test of A1: float32 Qwen2.5-Coder-1.5B on 2 CPU cores took ≈ 10 min for the first response (prompt prefill
dominates), i.e. > 2 days for 410 oracles. That pilot (1 development response) was stopped and discarded; it is not a
result. Replacement, registered before any judge output is analysed: **B7-small-cpu** = official GGUF build
`Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF` (`qwen2.5-coder-1.5b-instruct-q8_0.gguf`, repo revision
f86cb2c1fa58255f8052cc32aeede1b7482d4361) run with llama.cpp (llama-cpp-python 0.3.16), greedy decoding (temperature 0),
256 new tokens, context 4,096, the same chat template, prompt and strict parser. Everything else as in A1
(c* on the fixed stratified 200-oracle development subsample; E5 scored once; E7 scored once after it is built).
The 7B judges and E6 generation remain GPU workloads (notebooks 10, 11).

## Amendment A3 (2026-12-22, before any corpus II prediction of the fine-tuned encoder exists)

Notebook 11 (Colab, NVIDIA A100-SXM4-80GB) scored the fine-tuned UniXcoder competitor (B5 fine-tuned) on corpus I
only: the harness did not keep the model weights and had no corpus II path. To score corpus II once, the final model
is retrained with exactly the registered procedure (all 803 development oracles, seed 20261221, 3 epochs, lr 2e-5,
batch 16, length 512) by `experiments/advanced/finetune_score_e7.py`, on a GPU, and applied to corpus II with the
development threshold already stored (tau_dev = 0.76). Nothing is fitted or selected on corpus II. The retrained model
also re-predicts corpus I; that file (`e5_recheck_predictions.csv`) is a reproducibility check only, and the
benchmark keeps the original corpus I predictions. The 7-8B judges were scored on both corpora by notebook 11 as
registered (4-bit NF4, greedy, 256 tokens, development-selected c*).

### Amendment A3b (2026-12-22 17:10 UTC, before any corpus II prediction of the fine-tuned encoder exists)

No GPU run of A3 was returned. The same script, unchanged, is executed once on the project's CPU workspace
(2 cores, torch 2.5.1 CPU, transformers 4.46.3, float32). Procedure, seed, hyper-parameters, development threshold and
the reporting rules of A3 are unchanged; only the device differs, and it is recorded in RUN_INFO.json. The corpus I
re-prediction quantifies the effect of the device change against the original A100 predictions. If the run does not
complete, the fine-tuned encoder is reported as not evaluated on the second cross-project population.

## Amendment A4 (2026-12-22 18:30 UTC, before any corpus II prediction of the fine-tuned encoder exists)

The CPU run of A3b was stopped twice by the memory limit and returned no prediction. A3 is executed instead on a GPU by
`notebooks/16_unixcoder_confirmatory_comparison.ipynb` (Google Colab Pro, GPU and High-RAM), with the script, procedure,
seed, model revision, development threshold (tau_dev = 0.76) and reporting rules of A3 unchanged. GraphOracle-AI is not
re-run: the notebook checks the SHA-256 of its frozen prediction tables before training starts.
The analysis (`campaign/experiments/unixcoder_head_to_head.py`) reproduces the registered seven-endpoint family of the
benchmark exactly (checked against `campaign/results/BENCH-<pop>`). It adds a secondary, descriptive family, Holm-corrected
on its own: cost J(5,5) at a matched human-review budget (the competitor reviews as many oracles as SEV, its least
confident ones) and the share of bug-revealing tests kept, with and without that budget (margin 0.02), plus Cohen's h
for proportions. Whatever the outcome (superior, inferior, inconclusive), it is reported.
