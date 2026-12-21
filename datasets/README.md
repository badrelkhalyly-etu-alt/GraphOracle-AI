# Datasets

| Release file | Content | Ground truth |
|---|---|---|
| `release/GO-D4J-lang.jsonl` | oracles from Defects4J **Commons Lang** bugs (main dataset) | differential execution buggy → fixed, 2 runs each |
| `release/GO-D4J-math.jsonl` | oracles from Defects4J **Commons Math** bugs 1–40 (external, project held out) | same |
| `release/GO-LLM-lang.jsonl` | **LLM-generated** test oracles for 20 Lang bugs (corpus E3; prompts and raw tests in `experiments/llm_corpus/`) | differential execution, same protocol; never used for training |
| *(not redistributed)* E2 | Molinelli et al. (ASE 2025) dataset mapped by `adapters/molinelli_ase2025.py` (external, different schema). Its repository carries **no licence**, so the mapped instances are not included; rebuild locally with `scripts/fetch_third_party.sh` then `python datasets/adapters/molinelli_ase2025.py`. `manifests/molinelli_instance_ids.csv` lists the 2,005 adapter instance IDs (1,514 after de-duplication in the experiments) | by construction (developer oracle = VALID, logical negation / foreign literal = INVALID) — **not** executed |
| `release/oracles.csv` | tabular view of all released oracles (no source bodies / CFG) | `label`, `differential_cell` |
| `manifests/bugs.csv` | every considered bug, inclusion status, exclusion reason, revisions, issue URL | — |
| `processed/<dataset>/<bug>.json` | per-bug records as produced by the pipeline (incl. developer-test runs, mutation log) | — |

Integrity: `release/SHA256SUMS`.

Release files contain every *raw* instance (Lang 1,005; Math 49; LLM 103). Exact duplicates (same assertion text within a test method and same differential cell) are removed by the experiment scripts, giving the 803 Lang and 40 Math oracles reported in the paper.

## Datasheet (GO-D4J)

**Motivation.** Evaluate whether a test oracle agrees with the intended behaviour, in particular oracles that
*pass* on defective code (implementation-derived oracles) and legitimate oracles that *fail* on it.

**Source.** Defects4J (`active-bugs.csv`, `patches/<id>.src.patch`, `trigger_tests/<id>`) and the Apache
Commons Lang / Math git histories. The buggy version is the fixed revision with Defects4J's isolated
`src.patch` applied; tests always come from the fixed revision (Defects4J convention).

**Inclusion.** A bug is included iff every trigger test fails or errors on the buggy version and passes on the
fixed version in **two** repeated runs (JDK 8, JUnit 4.12). Exclusion reasons are kept in `manifests/bugs.csv`
(no assertion statement in trigger tests — expected-exception oracles only; pre-Java-5 sources that do not
compile with JDK 8; trigger tests not reproduced).

**Instances.** Each assertion statement of the trigger test methods (and of helper methods they call) is executed
as an independent *soft assertion*; candidate oracles are inserted after it and evaluated in the same state:

| `variant` | meaning | typical cell |
|---|---|---|
| `dev` | developer assertion | `PP` (non-target) or `FP` (bug-revealing) |
| `obs` | implementation-derived oracle: expected value := value observed on the buggy code | `PF` (green but wrong) |
| `flip` | polarity inversion of a unary oracle | `FF` / `PF` |
| `swap` | expected value := another same-kind literal used in the same test class | `FF` |
| `off1` | integer expected value ± 1 (only when no literal is available) | `FF` |

`label` = VALID iff the oracle passes on the fixed version in both runs. Oracles that error on the fixed version,
are never reached, are flaky, have an unresolved focal method, or whose re-evaluation changed state
(side-effect check) are excluded and counted in `excluded_oracles`.

**Fields used as evidence** (allowed at inference): `assert_*`, `expected`, `actual`, `focal`, `requirement`
(Javadoc of the focal method *in the buggy version*), `method_source`, `cfg`, `coverage` (JaCoCo, buggy version),
`exec_buggy`, `mutation_score` (buggy version). **Ground-truth / construction fields** (never features):
`label`, `label_cell`, `label_exec_fixed`, `variant`, `parent`. `goengine.features.Evidence` raises an error if a
feature builder reads them.

**Known limitations.** Single ecosystem (Java, Apache Commons); candidate oracles are derived
from developer tests (the separate LLM corpus E3 addresses this, at small scale); Defects4J is likely part of LLM
pre-training corpora (irrelevant for the Tier-1 models trained here, relevant for any LLM judge).
External labels for the Molinelli adapter are constructive (negation/foreign literal) and assume the
developer oracle holds on the released code.

**Licences.** Apache Commons sources: Apache-2.0. Defects4J metadata: MIT. Molinelli et al. dataset: no licence found in
https://github.com/darthdaver/llm-prompts-empirical-study (checked 2026-12-21) — not redistributed; only the adapter,
the audit scripts, instance IDs and aggregate results are released. LLM corpus: generated tests are released with
their prompts and a provenance manifest; check the model provider's output terms before reuse.

### Campaign S2 populations (not part of the v1 release files)
| path | population | labels |
|---|---|---|
| `processed/external_gitbug/` | E1 — GitBug-Java (MIT) developer assertions, 34 bugs, 32 projects | VALID only; method-level recorded outcomes + documented assertion-level rules |
| `processed/external_gitbug_e4/` | E4 — constructed challenge variants of E1 | constructed, not executed |
| `processed/llm_math/` | E3b — genuine LLM-generated oracles, Commons Math | executed (buggy/fixed, ×2) |
E1/E4 instances contain short excerpts (focal methods, test assertions) of 32 open-source projects under their own
licences; check each project's licence before any public redistribution (see `adapters/gitbug_java/inclusion_log.json`).
