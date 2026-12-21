# Research evidence (cumulative)

## S1 — 2026-12-21
**Baseline reproduction.** Re-running B7_full and G5_globalSlice inside the new experiment reproduces the frozen v1 metrics exactly (B7: coverage 0.291, risk 0.181, FAR 0.097, AURC 0.176), confirming the frozen partitions and seeds.

**Late fusion (EXP-S1-01)** — GO-D4J Lang, 803 oracles (308 invalid), 3×5 grouped CV, mean over repeats (sd):
| model | rule | coverage | sel. risk | FAR | FRR | HRR | AURC | full-cov acc | MCC |
|---|---|---|---|---|---|---|---|---|---|
| B1 majority (always VALID) | – | 1.000 | 0.384 | 1.000 | 0.000 | 0.000 | – | 0.616 | 0.000 |
| B7_full (v1, concatenation) | fixed | 0.291 (0.05) | 0.181 (0.04) | 0.097 | 0.027 | 0.709 | 0.176 | 0.785 | 0.537 |
| G5_globalSlice (concatenation) | fixed | 0.290 | 0.162 | 0.092 | 0.020 | 0.710 | 0.178 | 0.775 | 0.517 |
| F_simplex (late fusion, 3 channels) | fixed | 0.456 (0.13) | 0.109 (0.02) | 0.093 | 0.026 | 0.544 | 0.151 | 0.804 | 0.585 |
| F_simplex | crc | 0.461 | 0.103 | 0.084 | 0.026 | 0.539 | 0.151 | 0.804 | 0.585 |
| F_simplex without graph | fixed | 0.392 | 0.140 | 0.104 | 0.028 | 0.608 | 0.149 | 0.817 | 0.611 |
| F_simplex without semantic | fixed | 0.346 | 0.113 | 0.102 | 0.000 | 0.654 | 0.189 | 0.776 | 0.531 |
| F_simplex without execution | fixed | 0.312 | 0.122 | 0.083 | 0.011 | 0.688 | 0.203 | 0.655 | 0.245 |
| F_gate (sample-dependent gate) | fixed | 0.655 | 0.179 | 0.162 | 0.089 | 0.345 | 0.143 | 0.799 | 0.574 |

Paired cluster bootstrap (repeat 0, 1,000 resamples of components), Holm-corrected over all compared pairs: F_simplex − B7: ΔAURC −0.055 [−0.101; −0.015]; Δcost S1 −0.346 (no bootstrap resample crossed zero; Holm-adjusted p < 0.05). F_simplex − A1_noCFG (frozen v1): ΔAURC −0.014 [−0.027; −0.002]. F_simplex_noGraph − F_simplex: no measurable difference in AURC.

**Interpretation (development evidence only).** The original GraphOracle-AI weakness was largely architectural: concatenating many weak graph scalars and TF-IDF features in one model diluted the strong channels. Training one model per channel and fusing calibrated decision values with convex weights raises decision coverage by 57 % relative (0.291 → 0.456) and lowers selective risk from 0.181 to 0.109 at equal FAR. The gain comes from the semantic and execution channels; the graph channel brings no measurable gain on GO-D4J.

**E3 (103 LLM oracles, 1 invalid).** Majority baseline accuracy 0.990 — every model is below it at full coverage, so accuracy is not informative here. With the graph channel, late fusion accepts more valid LLM oracles (coverage 0.505 vs 0.398) at lower risk (0.043 vs 0.065); the graph-only channel flags 25–36 % of the red-but-valid (bug-revealing) LLM oracles as BUG_FINDING.

**Fusion weights.** Learned simplex: semantic ≈ 0.38, graph ≈ 0.16, execution ≈ 0.45. The gate assigns 0.80 to execution when the oracle errors on the buggy version.

**Efficiency.** Training per fold: semantic 3.0 s, graph 0.6 s, execution 0.3 s, concatenated B7 3.0 s; inference ≈ 0.2 ms per oracle; fusion adds < 1 µs per oracle (2-core CPU).

**Resources (EXP-S1-03).** Blocked here: Hugging Face, Ollama registry, Maven Central, Zenodo, Google Cloud Storage. Reachable: GitHub via git. GitBug-Java: MIT licence, 199 bugs (2023), 192 with ≥ 1 developer test failing on the buggy and passing on the fixed version in the benchmark's own recorded runs (451 such test methods across 55 projects). Full GitBug-Java execution needs ≈ 130 GB downloads and Docker images (impossible here). GHRB: 16 verified-bug files; execution needs Maven.

## S2 — 2026-12-21 (development audits, then one confirmatory opening)

**Primary endpoint on development data (EXP-S2-03).** FAR at matched coverage 0.40 (denominator 308 invalid oracles; mean over 3 repeats, sd): F_simplex 0.058 (0.028), F_simplex_noGraph 0.060 (0.021), A1_noCFG 0.085 (0.025), B7_full v1 0.093 (0.031), G5 0.106 (0.035). Paired difference F_simplex − B7 (repeat 0, cluster bootstrap): −0.058 [−0.106; 0.000], p = 0.075 — **not significant at 5 %**; noGraph − B7: −0.049 [−0.096; −0.009].

**Graph evidence (EXP-S2-01).** Every invalid GO-D4J oracle has a valid twin with an identical graph vector (constructed variants share the assertion site); 85.9 % of oracles lie in graph-vector classes containing both labels; 59 distinct vectors for 803 oracles; the best possible graph-only accuracy (in-sample Bayes ceiling) is 0.661 vs 0.616 for the majority class. Standalone test AUC: static global 0.60, dynamic global 0.52, assertion static 0.54, assertion dynamic 0.54, all 0.58. Adding any of them to semantic + execution fusion *raises* the per-fold test AURC (0.118 → 0.128–0.137). Within execution strata, static global CFG features reach AUC 0.68 among passing oracles (possible component confound). Coverage is test-method-level, so "assertion-level dynamic" evidence is approximate.

**Mutation baseline (EXP-S2-02).** The B3 threshold is 0.0 in all folds: among passing oracles, mutation score predicts *invalidity* (AUC 0.243; mean score 0.25 for valid vs 0.56 for invalid) — implementation-derived wrong oracles are strong oracles.

**crc-form rule (EXP-S2-04).** F_simplex: mean test joint risk 0.055 (α = 0.05), above α in 5/15 folds; selective risk 0.098. No guarantee is claimed.

**New populations.** E1 GitBug-Java: 34 bugs, 32 projects, 1,150 valid developer assertions (60 from bug-revealing methods); assertion-level outcome derivable for 1,096 (R-pass 1,090, R-prefix 5, R-msg 1), method-level only for 54; 800 assertions excluded (unresolved focal). E4: 606 constructed (303 / 303). E3b: 17 prompts → 16 compiling classes → 65 labelled genuine LLM oracles (50 PP, 15 FP, **0 invalid**); of 41 excluded for unresolved focal, 2 fail on the fixed version.

**Confirmatory external evaluation (EXP-S2-05, frozen models, opened once).**
| population | model | rule | coverage | FRR [95 % CI] | FAR [95 % CI] | HRR | AURC |
|---|---|---|---|---|---|---|---|
| E1 (1,150 valid, 32 projects) | candidate | fixed | 0.173 | 0.000 | n/e | 0.827 | – |
| | v1 B7 | fixed | 0.647 | 0.000 | n/e | 0.353 | – |
| | B1 pass/fail | – | 0.953 | 0.001 [0.000; 0.005] | n/e | 0.047 | – |
| E3b (65 valid LLM oracles) | candidate | fixed | 0.400 | 0.015 [0.000; 0.051] | n/e | 0.600 | – |
| | v1 B7 | fixed | 0.231 | 0.000 | n/e | 0.769 | – |
| | B1 pass/fail | – | 1.000 | 0.231 [0.103; 0.391] | n/e | 0.000 | – |
| E4 (303 / 303 constructed) | candidate | cov 0.40 | 0.399 | 0.152 [0.059; 0.257] | 0.224 [0.091; 0.385] | 0.601 | 0.463 |
| | noGraph | cov 0.40 | 0.399 | 0.119 | 0.241 [0.120; 0.386] | 0.601 | 0.444 |
| | v1 B7 | cov 0.40 | 0.399 | 0.000 | 0.386 [0.258; 0.532] | 0.601 | 0.472 |
n/e = not estimable (no invalid oracles). E4 paired ΔFAR candidate − v1: −0.162 [−0.265; −0.071] (project bootstrap), together with higher FRR; per-construction AUCs 0.50–0.56 for every model.

On the 15 red-but-valid E3b oracles: pass/fail rejects all 15; candidate → 13 HUMAN_REVIEW, 1 BUG_FINDING, 1 REJECT; v1 → 15 HUMAN_REVIEW. On the 60 assertions of bug-revealing E1 methods: candidate (fixed) 60 to review; v1 accepts 28, reviews 32.

**Interpretation.** (1) Late fusion's development gain does not transfer as a workload gain to new projects: its frozen threshold becomes more conservative (E1 coverage 0.17). (2) Without execution evidence, none of the models separates constructed wrong expected values on unseen projects (E4 AURC ≈ 0.46); semantic evidence is the limiting factor. (3) With genuine LLM tests, the dominant risk is not wrong oracles but the loss of bug-revealing ones by pass/fail filtering (23 % of E3b, 15 % of E3); keeping them through calibrated abstention is the externally supported benefit.
