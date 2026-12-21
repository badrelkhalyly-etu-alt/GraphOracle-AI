# Publication readiness gate (status 2026-12-21, extended manuscript v3)

| Item | Status |
|---|---|
| Research gap supported by verified literature | done — 54 references (22 from 2025–2026, 15 recent indexed items added for IEEE Access); DOIs checked against Crossref, arXiv entries against the arXiv API; 2 entries corrected, 1 claim narrowed (see `docs/manuscript/CHANGELOG.md`); authors' prior work cited (6 DOI-verified items) |
| Originality identified and justified | done — gaps G1–G5 (Tables I–II), contributions C1–C6 (Table XIV, `docs/manuscript/CONTRIBUTION_TRACEABILITY.md`) |
| Method mathematically defined | done — Definitions 1–3, Eqs. (1)–(11), notation (Table III), Algorithms 1–6 |
| Implementation functional | done — 34 Python tests, 3 Node tests, frontend builds; native end-to-end run of API + PostgreSQL + engine + UI |
| CFG contribution measured or limits reported | done — 4-way CFG study; slicing helps on LLM oracles, no-CFG view keeps the best AURC on GO-D4J (reported) |
| Calibration / abstention studied | done — 4 calibrators × 2 threshold rules, inner out-of-fold only; target risk not met on unseen components (reported) |
| Genuinely LLM-generated tests | partial — 20 classes / 103 oracles from one model (Claude Opus 5.5); open-source replication script provided, not run (model hubs unreachable) |
| Fair comparative evaluation | done — same folds, same instances |
| Authentic experimental outputs | done — all raw predictions released |
| Data leakage investigated and prevented | done — guarded features, component splits, dedup, artifact probe |
| Third-party licences | checked — Apache-2.0 (Commons), MIT (Defects4J); Molinelli et al. dataset has no licence → not redistributed (adapter, IDs and aggregates only) |
| Limitations / threats reported | done — separate sections |
| GitHub artifacts complete | done — local git commit and tag; **push / public release subject to the authors' authorisation** |
| Lockfiles | done — `requirements.lock` (pip-compile), `package-lock.json` (backend, frontend) |
| Notebooks execute | done — 8/8 executed from clean kernels |
| Manuscript consistent with results | done — numbers generated from `results/` (regeneration gives identical macros) |
| Docker | compose file valid; images not built here (registry unreachable) |
| **Open before submission** | authors' and affiliations' confirmation by every author; OpenMRS / HAPI FHIR bugs not supplied; Docker build on a networked machine; IEEE Access template applied (author photos, three biographies and funding statement to complete); repository URL for notebooks (`GRAPHORACLE_REPO_URL`) |
