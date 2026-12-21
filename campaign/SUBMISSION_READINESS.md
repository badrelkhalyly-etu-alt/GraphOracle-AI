# Submission readiness — IEEE Access — after S3

| Criterion | State |
|---|---|
| Originality | defensible if framed on verdict/action separation, calibrated abstention and the empirical insights; no novelty claimed for SOEG relations or late fusion |
| Confirmatory evidence | **yes, conditional**: fresh pre-registered E5 (3 projects, 210 oracles) — advantage over pass/fail confirmed on FAR, FRR, bug-revealing preservation |
| Superiority of refinements over v1 | **not confirmed** (inconclusive) — must be stated |
| Genuine LLM invalid oracles | **not established** (3 of 203; E6 prepared) — must be a stated limitation, and the LLM part framed around red-but-valid preservation |
| Formalisation ↔ code | decision rules, SOEG, resolution, mutation definitions documented |
| Reproducibility | strong: pre-registrations, freeze tags, write-once confirmatory scripts, hashes, tests |
| Verdict | **ready for manuscript rewriting under the conditional framing (S4)**; not ready for a claim of general superiority or of genuine-LLM false-acceptance performance |


## Final submission-readiness audit (2026-12-21)

| Item | State | Evidence / action |
|---|---|---|
| Manuscript, IEEE Access class, ≤ 20 pages | ✅ 19 pages, 0 LaTeX errors, 0 undefined references | `paper/GraphOracle-AI_IEEEAccess.pdf` |
| Title, descriptive configuration names, no session names | ✅ | D25, D26 |
| Confirmed vs exploratory separated | ✅ | Sec. V-D, VI-A (exploratory), VI-B (confirmatory) |
| Negative / inconclusive results kept | ✅ | F1–F3, SEV vs CV, review-expensive region, rare genuine invalid |
| Costs labelled hypothetical | ✅ | Sec. III-I, Table VI caption, README |
| References verified (Crossref/ACL/arXiv) | ✅ new 8 entries; ⚠ the two July-2026 arXiv preprints are mentioned only in the dossier, not cited in the paper | `paper/references.bib` |
| Advanced competitors B5–B7 | ❌ not executed (L18); stated in RQ5, no claim made | notebook 11 |
| E6 genuine generation | ❌ not executed (L19) | notebook 10 |
| Author list, affiliations, corresponding author, CRediT | ⚠ to confirm by every author; Soumia Ziti removed (was in previous versions and LICENSE) | D28 |
| Author photos and biographies | ⚠ placeholders (`paper/photos/`) | authors |
| Public repository, release, DOI, Colab links | ⚠ not published (authorisation required); links are placeholders + `scripts/set_colab_links.py` | README §12 |
| Tests | ✅ Python 45 passed; backend 3 passed; frontend builds | — |
| Third-party data | ✅ Molinelli not redistributed; GitBug-Java MIT; Defects4J MIT | `datasets/README.md` |
| Secrets | ✅ none in repository (no keys; HF access needs none) | — |

**Verdict.** Ready for an internal author review and, after author confirmation of the author block, submittable with the
scope stated in the paper (no claim against encoders, NLI models or LLM judges). Executing notebook 11 before submission
would remove the main reviewer objection anticipated (RQ5); it changes no other result.
