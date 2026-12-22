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


## Final status declaration (2026-12-22, before the single authorised Colab campaign)

**NOT READY — ESSENTIAL EXPERIMENTAL EVIDENCE MISSING.**

Measured evidence available now: on E5 every frozen configuration beats pass/fail filtering on FAR (SEV −0.169
[−0.272; −0.051]), FRR (−0.430 [−0.548; −0.320]), MCC (+0.125) and invalid-F1 (+0.050) (Holm p = 0.004–0.021), keeps
52/52 bug-revealing oracles, and is cheaper than filtering only where 15c_FA + 52c_FR > 148c_HR; between configurations
nothing is significant. Missing: (i) the frozen comparison with B5 (UniXcoder, frozen and fine-tuned), B6 (DeBERTa NLI)
and B7 (Qwen2.5-Coder, DeepSeek-Coder, Granite Code) — zero competitors executed; (ii) E6 genuine generation (306
classes) — not executed; genuine invalid oracles measured so far: 2 (one per population). Both are the remaining
mission of the final directive, so the manuscript cannot yet carry the comparative section it requires.

**Decision rule fixed now, applied once to the imported Colab results:**
* READY — ADVANCED COMPARATIVE ADVANTAGE ESTABLISHED iff, for **every** executed competitor among B5–B7, at least one
  frozen GraphOracle-AI configuration has a Holm-significant (p < 0.05, EXP-F-01 family) advantage on the primary
  endpoint FAR@0.40 or on FAR at the operating point, with no Holm-significant disadvantage on FRR.
* READY — CONDITIONAL EMPIRICAL CONTRIBUTION otherwise, provided notebook 11 ran to completion for B5, B6 and at least
  one B7 family (results reported whatever their direction), and E6 is either reported or its non-execution stated.
* NOT READY remains if notebook 11 cannot be executed.
The Colab results cannot change any already reported number; the GraphOracle-AI models stay frozen.

## Final status after the consolidation campaign (2026-12-22)

**READY FOR SUBMISSION — CONDITIONAL EMPIRICAL CONTRIBUTION** (pending the authors' confirmations listed below).

Decision by the rule fixed on 2026-12-22 before the competitors were run: ADVANCED status required a Holm-significant
advantage on FAR@0.40 or FAR at the operating point against **every** executed competitor. Measured: against UniXcoder
head (ENC), DeBERTa NLI and the Qwen2.5-Coder-1.5B judge, FAR@0.40 and FAR are inconclusive on both corpora
(closest: judge on corpus II, ΔFAR@0.40 −0.193 [−0.345; −0.033], Holm p = 0.091). → not ADVANCED.
CONDITIONAL criteria met: ENC, NLI and one judge family executed with pinned revisions; results reported whatever their direction.

| Criterion | Assessment (measured evidence only) |
|---|---|
| ORIGINALITY | Verdict/action separation with cost-sensitive break-even analysis, assertion-level semantic evidence graph, pre-registered two-corpus evaluation of oracle verification against pretrained and LLM verifiers. Building blocks (late fusion, calibration, NLI) are standard and not claimed as novel. |
| EFFECTIVENESS | vs pass/fail, coverage and mutation filtering on both corpora: FAR −0.17/−0.23, FRR −0.43/−0.35, J(5,5) −0.89/−0.84, 100 % bug-revealing oracles kept (Holm p ≤ 0.028). Review rate 0.71/0.67. |
| SUPERIORITY | Conditional: cheaper than filtering iff errors cost > ≈2.2 reviews; vs ENC/NLI superior on review (both), AURC and J (corpus II); vs judge superior on FRR, J, AURC, MCC (corpus I); no superiority at matched coverage over any competitor; no significant difference between GraphOracle-AI configurations except lower review for SEV. |
| ROBUSTNESS | Two pre-registered corpora, 6 unseen projects, seeds 5/5 on development; RAC and Bayes rule did not replicate (negative results reported); genuine invalid LLM oracles too rare (1 per population). |
| REPRODUCIBILITY | Pinned packages and model revisions, frozen models with checksums, write-once predictions, 102/102 manuscript numbers verified against outputs, notebooks 01–08 and 12–15 executed (CPU), notebook 09 executed on Colab T4, tests pass. GPU notebooks 10–11 prepared, not executed. |

**Authors must confirm before submission:** author list, affiliations, corresponding author, biographies and photos
(two photos are low resolution); the generative-AI disclosure paragraph; the LICENSE holder line; push of the repository.


## Final status after integrating notebooks 09–11 (2026-12-22, evening)

**READY FOR SUBMISSION — CONDITIONAL EMPIRICAL CONTRIBUTION** (authors' confirmations pending, see
`docs/FINAL_SUBMISSION_CHECKLIST.md`).

* Established: large, significant reductions of false acceptance and false rejection versus filtering on both
  cross-project benchmarks; preservation of all bug-revealing tests; significant advantages over the 7–8B LLM judges
  (ranking, MCC, cost) and over DeepSeek-Coder at matched coverage on the Commons benchmark; less review than
  frozen-embedding and entailment verifiers.
* Not established: superiority at matched coverage on the unseen ecosystem; superiority over UniXcoder fine-tuned;
  added value against filtering on oracles written by open-weight LLMs beyond bug-revealing test preservation.
* Rule fixed before the competitors were run: "advanced comparative advantage" required a Holm-significant advantage at
  matched coverage against every competitor on both benchmarks — not met, hence the conditional status.
