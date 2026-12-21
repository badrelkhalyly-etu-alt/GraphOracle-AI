# Campaign status — IEEE Access consolidation

**Current phase:** Day 1 (evidence and foundations) — session S1 finished 2026-12-21. Hour allocations of the 72-hour plan are planning targets; measured compute in S1 ≈ 6 min of experiments.

## Completed in S1
- Frozen baseline (`baseline-v1-frozen`), 45 artefacts hashed, release checksums verified OK.
- Resource audit: model hubs and Maven Central unreachable; GitHub reachable; GitBug-Java and GHRB cloned and inspected.
- EXP-S1-01 late evidence fusion (4 fusion forms + 3 channel ablations) and EXP-S1-02 decision rules (fixed, class-wise, conformal-risk-control form, Bayes cost rule × 3 hypothetical scenarios), with extended metrics (MCC, balanced accuracy, per-class precision/recall, expected cost), majority baseline, paired cluster bootstrap with Holm correction, latency.
- Primary endpoint pre-declared (DECISIONS D3).

## Key measurements (development evidence)
- Late fusion F_simplex vs original B7: coverage 0.291 → 0.456, selective risk 0.181 → 0.109, HRR 0.709 → 0.544, AURC 0.176 → 0.151 (Δ −0.055 [−0.101; −0.015]).
- Graph channel: no measurable gain on GO-D4J; helps acceptance of valid LLM oracles (E3, 1 invalid only).

## Files created / modified in S1
- `campaign/` (this folder): STATUS, DECISIONS, NEXT_RUN, EXPERIMENT_LOG.csv, LIMITATIONS, RESEARCH_EVIDENCE, SUBMISSION_READINESS, baseline_v1/, experiments/exp_s1_fusion_decisions.py, experiments/summarise_s1.py, results/EXP-S1/*
- `decision-engine/goengine/models.py`: stores inner OOF decision values (`z_oof`) and adds the `C_graphAll` view (no effect on v1 results; verified by exact reproduction of B7).

## Unresolved questions
- Does late fusion keep its advantage on a never-opened partition (GitBug-Java E1, new LLM corpus)?
- Is the graph channel's benefit on LLM oracles real or an artefact of 1-invalid E3?
- Why is B3 mutation identical to B1 (L13)?

## Blockers
Model hubs (encoders, open-weight LLMs), Maven Central (OpenMRS, HAPI FHIR, GHRB builds), Docker Hub.
