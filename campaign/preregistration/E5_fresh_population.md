# Pre-registration — fresh confirmatory population E5 (written 2026-12-21, session S3, before any E5 label is inspected)

**Population.** All active Defects4J bugs of three projects never used in GraphOracle-AI so far: Apache Commons CLI
(39 bugs), Commons CSV (16), Commons Codec (18). Repositories cloned from github.com/apache (Defects4J revision ids);
dependency jars from the Defects4J `lib/` directories. Processing: the unchanged GO-D4J pipeline
(`experiments/build_dataset.py`): developer trigger-test assertions plus candidate variants (dev, obs, flip, swap, off1),
differential execution twice on buggy and fixed, coverage with JaCoCo; mutation stage disabled (`GO_MUTANTS=0`) for
budget reasons (B3 not evaluated on E5). Exclusions are logged per bug and per oracle.

**Label status.** Labels are executed (differential), but invalid oracles are *constructed* variants, as in GO-D4J;
results on E5 therefore speak to cross-project transfer of oracle verification for executed, constructed populations —
not to genuine LLM oracles.

**Frozen before opening.** Architecture, feature representation, decision rule and thresholds selected in S3 on
development populations only (GO-D4J Lang; Math-dev; E1/E3/E3b/E4, which are inspected and therefore development
data). The frozen model file hash is written to `campaign/models/FROZEN_S3.json` and git-tagged before E5 is scored.
E5 is scored once by a write-once script.

**Primary endpoint.** False acceptance rate at matched decision coverage 0.40 (label-free: 40 % most confident oracles
of E5 are decided), denominator = all invalid E5 oracles; cluster bootstrap by bug (2,000 resamples) and per-project
values. Co-primary: AURC.

**Secondary endpoints.** FRR; bug-revealing oracle preservation (share of red-but-valid oracles not rejected);
automatic bug detection (share of red-but-valid oracles decided BUG_FINDING); human-review rate; selective risk;
per-project (cross-project) results; Brier.

**Compared policies.** Frozen S3 candidate; frozen v1 B7_full; B1 pass/fail; always-retain-and-review (every oracle
kept and sent to human review: FAR 0, FRR 0, HRR 1, no automatic decision); always-VALID majority.

**Decision rule for claims.** A conditional advantage is claimed only if the 95 % bootstrap interval of the paired
difference (candidate − comparator) excludes 0 on the primary endpoint; otherwise the result is reported as
inconclusive. No re-analysis with different settings will be presented as confirmatory.

**Addendum (same day, before any E5 label was inspected).** A first build attempt (Cli-1…Cli-15) showed that most
oracles were excluded as `unresolved_focal` (counts only; no label was looked at). The build was stopped, the
type-aware focal resolver of S3 Priority 4 was added as a fallback (v1 resolutions unchanged), and E5 is rebuilt from
scratch with it (`GO_TYPE_AWARE=1`). Exclusion counts of both runs are kept in `datasets/processed_e5/BUILD_NOTES.md`.
