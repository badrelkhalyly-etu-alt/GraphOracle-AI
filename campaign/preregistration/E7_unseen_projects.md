# Pre-registration — E7: new confirmatory population on previously unseen projects
(written 2026-12-22, before any E7 oracle is built, labelled or scored)

**Why.** E5 labels have been inspected; any configuration developed in the final consolidation cycles may be
evaluated only on a population never used before. E7 is that population and is opened once.

**Projects.** Defects4J **Gson**, **JacksonCore** and **Commons Compress** — never used anywhere in this project
(not in development, external, E5 or E6 data). Repositories cloned from GitHub (google/gson, FasterXML/jackson-core,
apache/commons-compress). All active bugs of each project are attempted, in numerical order; a project's build stops at
a wall-clock budget of 90 min (bugs not reached are logged as `not_attempted`, never selected by outcome).

**Construction (identical to E5).** `experiments/build_dataset.py`, JDK 8, trigger tests of the fixed revision,
soft assertions, derived invalid variants (obs, flip, swap, off1), two runs per version, differential labels
(Eq. 1 of the paper), type-aware focal resolution on, component-level deduplication. Mutation stage **on**
(`GO_MUTANTS=6`) so that the mutation baseline can be evaluated. Inclusion log and every exclusion kept.
Invalid oracles are *derived variants*, labelled by differential execution — they are reported as such and never
pooled with genuine LLM-generated oracles.

**Methods scored (all frozen before E7 is built, thresholds from development data only).**
PF, PF+R, COV (B2), MUT (B2-mutation, fitted on GO-D4J), CV, LFV, SEV, any configuration frozen at the end of the
development cycles of the final consolidation (tag `cycles-frozen`), B5 UniXcoder frozen head, B6 DeBERTa NLI,
B7-small Qwen2.5-Coder-1.5B judge (amendment A1); GPU competitors (fine-tuned B5, 7B judges) only if their notebook
has been run on Colab before E7 is opened, otherwise reported as not executed.

**Endpoints and margins (fixed now).**
* Primary: FAR at matched decision coverage 0.40 (denominator: all invalid oracles).
* Key secondary: FRR at the operating point; human-review rate (HRR) at the operating point; preservation and automatic
  detection of bug-revealing oracles; FA and FR at the matched review budget of the frozen SEV operating point;
  J per oracle at the balanced cost profile (c_FA = c_FR = 5, c_HR = 1).
* Superiority of A over B on an endpoint is claimed only if (i) the 95 % bug-cluster bootstrap CI of the paired difference
  excludes 0 in the favourable direction, (ii) the Holm-adjusted p (within the pair's endpoint family) is < 0.05, and
  (iii) the point estimate exceeds the meaningful margin: FAR 0.02, FRR 0.02, HRR 0.05, ΔJ 0.10 per oracle.
  A non-significant difference is reported as inconclusive, never as equivalence or non-inferiority.
* Analysis: `campaign/experiments/exp_final_benchmark.py` applied to E7 (same code path as E5), 2,000 bootstrap
  resamples by bug, p-values (1 + #extreme)/(B + 1).

**Status at registration.** Not built.

**Addendum 1 (2026-12-22, before any E7 label is inspected).** JacksonCore bugs failed to compile because the source
tree contains a Maven-filtered template (`PackageVersion.java.in`) that the project's own build turns into a Java file.
The builder now generates such files (placeholder version) as the project's build does. JacksonCore records that
failed for this reason were deleted and rebuilt; Gson records are unaffected (no template). Only build status and counts
were seen.

**Build completed (2026-12-22).** All active bugs attempted (no `not_attempted` entry); per-bug records in
`datasets/processed_e7/`. Only build status and oracle counts have been seen; labels are unopened until the
configurations of the final development cycles are frozen (tag `cycles-frozen`).
