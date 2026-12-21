# Campaign status — IEEE Access consolidation

**Current phase:** end of Day 2 activities (session S2, 2026-12-21). The planned 72-hour structure is a planning target; measured compute in S2 ≈ 25 min of experiments and data construction.

## Completed in S2
- Audits: mutation baseline (root cause found), graph evidence (root cause found: site-level indistinguishability), crc-form rule (formalised; joint vs selective risk; no guarantee), primary endpoint on development data (FAR at coverage 0.40 with CIs).
- GitBug-Java adapter (E1) with assertion- vs method-level granularity rules, provenance, inclusion log, tests; E4 constructed challenge population; E3b genuine LLM corpus on Commons Math (executed).
- Candidate frozen (FROZEN.json, tag `campaign-s2-frozen`) **before** the single external evaluation EXP-S2-05.
- Notebooks 09 (encoder) and 10 (open-weight generation) prepared; 09 dry-run verified; neither executed.

## Key measurements
- Development (GO-D4J): FAR@0.40 0.058 (F_simplex) vs 0.093 (v1), paired Δ −0.058 [−0.106; 0.000] — borderline.
- External E1 (1,150 valid, 32 projects): no model rejects valid oracles; candidate decides 17 % vs 65 % for v1 (worse workload).
- External E3b (65 genuine LLM oracles, 0 invalid): pass/fail rejects 23 % of valid oracles; candidate FRR 0.015.
- External E4 (constructed, no execution evidence): AURC ≈ 0.46 for all models (no discrimination).
- Genuine invalid LLM oracles: 3 / 213 executed LLM assertions.

## Files created / modified in S2
campaign: EXPERIMENT_LOG.csv, LIMITATIONS.md, DECISIONS.md, RESEARCH_EVIDENCE.md, STATUS.md, NEXT_RUN.md, SUBMISSION_READINESS.md, NOTEBOOK_STATUS.md, docs/decision_rules_formal.md, experiments/{fusionlib.py, exp_s2_*.py, freeze_candidate.py}, models/{FROZEN.json, *.pkl}, results/EXP-S2-0{1..5};
datasets/adapters/gitbug_java/{select_sample.py, sample_E1.json, adapter.py, make_e4_challenge.py, inclusion_log.json, e4_log.json, README.md, tests/}; datasets/processed/{external_gitbug, external_gitbug_e4, llm_math};
experiments/llm_corpus/{make_prompts.py, run_llm_corpus.py (Math support; excluded-oracle outcomes recorded), prompts_math.json, generated_math/};
decision-engine/goengine/models.py (z_oof stored; C_graphAll view); notebooks/09, 10; scripts/make_colab_notebooks.py.

## Unresolved scientific questions
1. Can any evidence channel discriminate wrong expected values without execution (E4)? Encoder channel (notebook 09) is the next test.
2. Does the graph channel help catch *genuine* wrong LLM oracles? Needs a corpus with enough of them.
3. How to transfer abstention thresholds to new projects without labels?

## Technical blockers
Hugging Face / Ollama (encoders, open-weight LLMs), Maven Central (OpenMRS, HAPI FHIR, GHRB, GitBug-Java builds), Docker Hub.
