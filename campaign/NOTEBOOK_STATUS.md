# Notebook execution status (verified 2026-12-22)

| Notebook | Hardware | Status | Evidence of execution |
|---|---|---|---|
| 01–08 | CPU | executed (clean kernel, outputs stored) | cell outputs in the notebooks |
| 09 semantic encoder | GPU T4 + Hugging Face | **executed** on Colab Tesla T4, 2026-12-22 | `campaign/results/EXP-COLAB-01/` (RUN_INFO.json, predictions, summary; checksums verified on import) |
| 10 open-weight LLM generation | GPU ≥ 22 GB + CPU | **executed** on Colab Pro, NVIDIA L4, 2026-12-22 | `experiments/llm_corpus/generated_*`, `results/genuine_llm_generation/`, `campaign/results/EXP-E6-CONF/` |
| 11 advanced competitors | GPU | **executed** on Colab Pro, A100 80 GB, 2026-12-22 | `results/advanced_comparisons/` (fine-tuned encoder: Commons benchmark only) |
| 12 genuine invalid oracles | CPU | executed (E3, E3b); E6 rows appear after notebook 10 | outputs in notebook |
| 13 cost-sensitive analysis | CPU | executed | outputs in notebook |
| 14 figures and tables | CPU | executed | outputs in notebook |
| 15 reproducibility pipeline | CPU | executed | outputs in notebook |

Validation of 09–11 in the build environment (no GPU, Hub CDN refused): all code cells parse; the E6 execution driver
(`experiments/llm_corpus/run_e6.py`) ran end-to-end on two existing E3b classes into a scratch folder and resumed
correctly (validation only, not a result); the judge's checkpoint/resume and strict parser were tested with a mock
backend whose outputs are refused by the harness; export → import round trip with sha256 verification passed.
| 16 | UniXcoder confirmatory comparison | executed on Colab Pro (Tesla T4, High-RAM 51 GB), 2026-12-22 18:39 UTC; archive imported with verified checksums; amendment A4 |
