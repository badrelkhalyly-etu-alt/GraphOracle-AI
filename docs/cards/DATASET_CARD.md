# Dataset card — GO-D4J and derived oracle populations

| Population | Path | Oracles / invalid / bugs | Labels | Licence of source | Redistributed |
|---|---|---|---|---|---|
| GO-D4J (Commons Lang), development | `datasets/processed/lang`, `datasets/release` | 803 / 308 / 41 | differential execution (fixed version, 2 runs each) | Apache-2.0 code, Defects4J MIT | yes |
| Confirmatory corpus I (Commons CLI, CSV, Codec) | `datasets/processed_e5` | 210 / 89 / 26 | differential execution | Apache-2.0 | yes |
| Confirmatory corpus II (Gson, Jackson-Core, Commons Compress) | `datasets/processed_e7` | 231 / 83 / 27 | differential execution; mutation scores included | Apache-2.0 | yes |
| GitBug-Java adaptation | `datasets/processed/external_gitbug_v2` | 1,419 valid / 37 bugs | developer tests | MIT | yes |
| Wrong-expected-value challenge set | `datasets/processed/external_gitbug_e4` | 606 / 303 | constructed | MIT | yes |
| Molinelli et al. (ASE 2025) | adapter only | — | constructed | no licence | **no** |
| LLM-generated oracles, Commons Lang / Math | `datasets/processed/llm_lang_v2`, `llm_math_v2` | 105 / 1, 94 / 1 | differential execution | Apache-2.0 (projects) | yes (generator: Claude Opus 5.5) |

**Construction.** Developer assertions of Defects4J trigger tests (fixed revision) are instrumented as soft assertions;
derived invalid variants: implementation-derived (expected = observed buggy output), flipped unary oracle, swapped
literal, ±1 perturbation. Label VALID iff the assertion passes on the fixed version in both runs. Exclusions (not reached,
error on fixed, flaky, unresolved focal method, side-effect mismatch) are logged per bug.
**Caveats.** Derived invalid oracles are easier than genuinely generated ones; differential labels assume the fix is
correct on the exercised inputs; Defects4J is likely in LLM training data.
**Internal identifiers** (used in pre-registrations and logs): E5 = corpus I, E7 = corpus II, E1 = GitBug-Java,
E2 = Molinelli, E3/E3b = LLM Lang/Math, E4 = challenge set, E6 = registered open-weight generation study (not executed).
