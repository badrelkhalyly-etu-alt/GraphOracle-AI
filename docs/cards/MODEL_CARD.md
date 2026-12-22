# Model card — GraphOracle-AI verifiers

**Task.** Given a Java test assertion (oracle), the Javadoc of its focal method, the method source, assertion-level
evidence and the outcome of the assertion on the implementation under test, estimate P(oracle valid) and map it to
ACCEPT / REJECT / BUG_FINDING / HUMAN_REVIEW. Not a test generator.

| Configuration | File | Channels | Operating rule | Status |
|---|---|---|---|---|
| Semantic-evidence verifier (SEV) — **recommended** | `campaign/models/candidate_S3_text_soeg_exec.pkl` | text (TF-IDF), Semantic Oracle Evidence Graph, execution; simplex late fusion | class-specific thresholds τ_V = 0.685, τ_I = 1 (never auto-rejects) | confirmed on two corpora |
| Concatenated verifier (CV) | `models/tier1_b7_full.pkl` | all features concatenated, logistic + Platt | τ = 0.821 | baseline, best ranking |
| Late-fusion verifier (LFV) | `campaign/models/candidate_F_simplex.pkl` | text, CFG/coverage graph, execution | τ = 0.799 | superseded |
| RAC-augmented verifier | `campaign/models/candidate_RAC_SEV.pkl` | SEV + DeBERTa-v3 NLI requirement–assertion consistency | τ_V = 0.708, τ_I = 1 | **not retained** (development gain not confirmed) |

**Training data.** GO-D4J: 803 oracles of Apache Commons Lang (41 Defects4J bugs), labels by differential execution.
Thresholds and fusion weights selected on inner grouped out-of-fold predictions only. Checksums: `campaign/models/FROZEN*.json`.

**Evaluation (frozen, scored once).** Corpus I (Commons CLI/CSV/Codec, 210 oracles) and corpus II (Gson, Jackson-Core,
Commons Compress, 231 oracles): see `campaign/results/BENCH-e5`, `BENCH-e7` and `campaign/SUPERIORITY_MATRIX.csv`.
SEV vs pass/fail: FAR −0.17/−0.23, FRR −0.43/−0.35 (Holm p ≤ 0.028); review rate 0.71/0.67; bug-revealing oracles kept 100 %.

**Intended use.** Triage of generated JUnit assertions for Java libraries with Javadoc, when the test can be executed
on the code under test and a human reviews abstentions. **Out of scope.** Code without documentation, oracles without
execution, deciding correctness without review, non-Java code. **Known failure modes.** Oracles that copy the buggy
output (detected at chance level); focal-method mis-resolution; high review workload (67–71 %).
**Ethical considerations.** Abstentions must be reviewed; a REJECT is a recommendation, not a proof.
**Loading.** scikit-learn 1.9.1 pickles — load only files from this repository.
