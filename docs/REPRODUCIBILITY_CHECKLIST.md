# Reproducibility checklist (IEEE Access submission)

| Item | Status | Where |
|---|---|---|
| Code for every reported number | ✅ | `campaign/experiments/`, `experiments/` |
| Exact package versions | ✅ | `requirements.txt`, `requirements.lock`; GPU notebooks pin transformers 4.46.3, torch 2.5.1 |
| Model revisions pinned | ✅ (commit hashes) | `experiments/advanced/model_registry.py` |
| Frozen models + checksums | ✅ | `campaign/models/FROZEN*.json`, `models/` |
| Random seeds | ✅ 20261221 (+ 20261222–25 seed study) | scripts, notebooks |
| Grouped partitions (no bug leakage) | ✅ component-level | `experiments/run_experiments.py` |
| Pre-registrations (corpus I, corpus II, generation study, competitor protocol) before data | ✅ git tags | `campaign/preregistration/`, `git tag` |
| Raw predictions | ✅ | `campaign/results/*/predictions*.csv.gz`, `e5_predictions.csv.gz` |
| Statistical procedures documented | ✅ cluster bootstrap by bug, (1+#)/(B+1) p-values, Holm | `exp_final_benchmark.py` |
| Manuscript numbers match outputs | ✅ 102/102 automated checks (manuscript kept outside the repository) | `campaign/experiments/verify_manuscript_numbers.py` |
| Tests | ✅ Python 45 + 3 judge tests; backend 3; frontend build | `make test` |
| Notebooks with honest status | ✅ 01–08, 12–15 executed (CPU); 09 executed (Colab T4); 10–11 prepared | `campaign/NOTEBOOK_STATUS.md` |
| CPU competitors (UniXcoder head, DeBERTa NLI, Qwen2.5-Coder-1.5B judge) | ✅ pinned revisions | `results/advanced_comparisons/` |
| GPU experiments (fine-tuned encoder, 7B judges, open-weight generation) | ⏳ prepared | `docs/COLAB_EXECUTION.md` |
| Dataset provenance and licences | ✅ | `datasets/README.md`, adapter READMEs |
| Third-party data not redistributed without licence | ✅ (Molinelli et al.) | `datasets/README.md` |
| Docker deployment | ✅ `docker compose up --build` | `docker-compose.yml` |
| File integrity | ✅ | `SHA256SUMS.txt` (repository root) |
| Public repository / DOI | ⏳ requires the authors' authorisation | README §12, `scripts/set_colab_links.py` |
