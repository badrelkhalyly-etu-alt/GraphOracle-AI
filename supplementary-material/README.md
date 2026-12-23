# Supplementary material

| File | Language | Pages |
|---|---|---|
| `GraphOracle_Supplementary_Material.pdf` | English | 38 |
| `GraphOracle_Supplementary_Material_FR.pdf` | French (translation of the English version) | 39 |

Reproducible end-to-end demonstration of GraphOracle-AI on SmartBank, a fictional banking application written for
teaching (Java 17, JUnit 4): workflow and architecture figures (S0–S7), procedures A (Maven plugin) and B (Docker),
screenshots of the application, the evidence viewer and the terminals, execution metrics and the Maven/Docker consistency check.

- The frozen SEV of this repository (`campaign/models/candidate_S3_text_soeg_exec.pkl`, SHA-256 `d5983b53…f318`,
  τ_V = 0.6846, τ_I = 1.0) is used unchanged; no model was retrained or re-thresholded.
- SmartBank is a demonstration, not a benchmark: its results are recorded inference results, reported as they are,
  including the unfavourable ones (e.g. FAR 0.611 on the defective variant), and they are not part of the experimental
  campaign of the paper.
- The SmartBank application, with its reproduction procedures (Maven plugin and Docker), CFG/SOEG generation and
  recorded reference results, is in [`../smartbank/`](../smartbank/) (see its README).
