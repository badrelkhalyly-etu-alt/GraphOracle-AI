# Campaign status — IEEE Access consolidation

**Current phase:** after S3 (2026-12-21). Day-3 activities done except the manuscript rewrite and the two external (Colab) runs. Measured compute in S3 ≈ 45 min (E5 build ≈ 20 min, SOEG study ≈ 15 min).

## Completed in S3
Type-aware focal resolution (tests; before/after counts) · SOEG representation and A–F comparison · threshold-transfer diagnosis and dev selection · mutation-paradox formalisation · notebooks 09/10 upgraded to a Colab Pro pathway (not executed) · E5 and E6 pre-registered · S3 candidate frozen · E5 built and opened once.

## Key measurements
- E5 (fresh, confirmatory): GraphOracle-AI (any version) vs pass/fail — FAR −0.15 to −0.18, FRR −0.35 to −0.43, bug-revealing preservation +0.81 to +1.00 (all CIs exclude 0). S3 vs v1: inconclusive.
- Development: SOEG is a real but largely redundant semantic signal; CFG representations carry no label information on constructed populations; thresholds fail to transfer because of channel compression and missing evidence.

## Files created / modified in S3
java-analyzer/goanalyzer/{resolve.py, semantic_graph.py}, java-analyzer/tests/test_resolve.py; experiments/build_dataset.py (new projects, GO_MUTANTS, GO_TYPE_AWARE), experiments/llm_corpus/{run_llm_corpus.py, make_prompts.py, prompts_{cli,csv,codec}.json}; datasets/adapters/gitbug_java/adapter.py (type-aware), inclusion_log_v{1,2}.json; datasets/processed/{external_gitbug_v2, llm_lang_v2, llm_math_v2}; datasets/processed_e5/; campaign/{preregistration/, docs/mutation_paradox.md, experiments/{exp_s3_*.py, freeze_s3.py, fusionlib.py}, models/{FROZEN_S3.json, candidate_S3_*.pkl}, results/EXP-S3-0{1..5}}; notebooks 09, 10; scripts/make_colab_notebooks.py.

## Unresolved questions
1. Genuine invalid LLM oracles at scale (E6, needs Colab).
2. Do code encoders / NLI probes separate wrong expected values without execution (notebook 09)?
3. Detecting oracles that encode the bug ('obs') without access to the fixed version — likely out of reach for implementation-side evidence.

## Blockers
Model hubs (09, 10), Maven Central (OpenMRS, HAPI FHIR, GHRB), Docker Hub.
