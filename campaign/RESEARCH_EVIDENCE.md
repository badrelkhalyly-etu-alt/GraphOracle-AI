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
