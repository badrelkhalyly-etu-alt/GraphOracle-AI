# Pre-registration — genuine LLM oracle generation campaign E6 (written 2026-12-21, session S3, before any generation)

**Budget (fixed).** ~~112 prompts (Lang 20,~~ **102 prompts (Lang 30** [erratum below], Math 17, Cli 30, Csv 12, Codec 13; built by
`experiments/llm_corpus/make_prompts.py`: buggy focal method + Javadoc only) × 3 open-weight model families
(Qwen2.5-Coder-7B-Instruct, DeepSeek-Coder-6.7B-Instruct, Granite-8B-Code-Instruct) × k = 1 completion,
temperature 0.2, top-p 0.95, seed 20261221, ≤ 1,536 new tokens. ~~336~~ **306** test classes [erratum below]. No resampling, no repair, no
selection of "interesting" outputs. A larger model may substitute only if the listed one cannot load; the substitution
is recorded in RUN_INFO.json.

**Execution and labels.** `experiments/llm_corpus/run_llm_corpus.py` (JDK 8, Defects4J checkouts), twice on buggy and
fixed; assertion-level labels VALID/INVALID by the outcome on the fixed version; type-aware focal resolution on;
every excluded assertion is logged with its outcome on the fixed version (`unresolved_focal_outcome_on_fixed`) so that
invalid oracles are never silently dropped; sensitivity analysis with and without excluded assertions.

**Populations kept separate.** E6-dev (Lang, Math prompts) is development data. E6-conf (Cli, Csv, Codec prompts) is
confirmatory: scored once by the model frozen for E5, with the same primary endpoint; if fewer than 10 invalid oracles
arise naturally, FAR is reported as not estimable and the population speaks only to FRR, bug-revealing preservation,
automatic bug detection and workload. Constructed or challenge oracles are never mixed in.

**Status at registration.** Prepared (notebook 10); not executed (model hubs unreachable from the build environment).

**Addendum (S4, before any generation).** Overlap with E5 (`campaign/results/EXP-S4-03/e6_overlap_with_e5.json`): all three
projects are shared; 19 of 55 E6-conf bugs and 7 focal methods also occur in E5. E6-conf is therefore *new generated
oracles on already-evaluated projects*, not an unseen-project validation; it will be reported separately for the 36
non-overlapping and the 19 overlapping bugs. An unseen-project LLM population would require prompts from Defects4J
projects not used anywhere so far (e.g. JxPath, Gson, Compress), which is listed as future work.

**Erratum (final campaign, 2026-12-21, before any generation).** The budget line above states "112 prompts (Lang 20 …)".
The prompt files frozen at registration (unchanged since tag `campaign-s3-frozen`) contain Lang 30, Math 17, Cli 30,
Csv 12, Codec 13 = **102 prompts**, i.e. **306 test classes** for 3 families × k = 1. The figure 112 (and "Lang 20")
was an arithmetic/transcription error in this document. The prompt files are the binding protocol and are not changed;
no prompts are added to reach 112, since that would alter the population after registration. Notebook 10 already
loads exactly these five files.
