# GitBug-Java adapter (E1) and E4 challenge construction

* **Source**: GitBug-Java (MIT licence), https://github.com/gitbugactions/gitbug-java — bug metadata in `data/bugs/*.json`
  (patches, commits, recorded GitHub-Actions test runs). Repositories are fetched from GitHub at the buggy commit
  (`*.java` only, sparse, depth 1). Nothing from GitBug-Java's 130 GB execution environment is needed or used.
* **Sample**: `sample_E1.json` (pre-registered: seed 20261221, ≤ 2 bugs per project, 60 bugs; written before any
  bug was processed; SHA-256 recorded in `campaign/EXPERIMENT_LOG.csv`).
* **Inclusion log**: `inclusion_log.json` (per bug: status, reason, assertion-level exclusions).
* **Schema mapping** (canonical GraphOracle-AI instance): test class/method, assertion (`assert_kind` normalised,
  `assert_style` = junit | junit5-qualified | assertj), focal method (receiver class, test-name convention, or local
  receiver traced to its definition), requirement = Javadoc of the focal method, CFG and assertion slice from the buggy
  source, `coverage = {}` (nothing executed here).
* **Execution evidence and granularity**: `method_outcome_buggy/fixed` = recorded test-method results
  (provenance `gitbug-java:actions_runs[1|2]`). `exec_buggy` (assertion level) is set only by the rules R-pass,
  R-msg, R-prefix documented in `adapter.py`; otherwise `NA` with `exec_granularity = method-only`. A method's outcome
  is never copied to all its assertions when the method failed.
* **Labels**: VALID only (developer assertions of methods recorded as passing on the fixed version). FAR is not
  estimable on E1.
* **E4** (`make_e4_challenge.py`): constructed invalid variants (off-by-one, altered string, inverted condition /
  nullness), ≤ 30 originals per project, execution evidence withheld for originals and variants; labels constructed,
  not executed. Never merged with E1.
* **Tests**: `tests/test_adapter.py`.
