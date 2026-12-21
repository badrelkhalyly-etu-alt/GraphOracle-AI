# Campaign status — IEEE Access consolidation (final)

**Phase:** final three-cycle campaign completed to the extent executable in the build environment (2026-12-21).

## Done
* S4 cost-sensitive analysis (EXP-S4-01), seed sensitivity/learning curve (EXP-S4-02), E6/E5 overlap (EXP-S4-03).
* Cycle A: competitor dossier (`docs/competitors/competitor_dossier.md`), frozen benchmark protocol + amendment A1, E6 erratum,
  B5–B7 implementations (`experiments/advanced/`) with parsing tests, notebooks 11–15, results export/import.
* Cycle B: benchmark harness on E5 (EXP-F-01; B1, B2, B3, B4, B8 executed), genuine-oracle analysis (EXP-F-02).
* Cycle C: manuscript rewritten (19 pages, IEEE Access class), README with Colab table (placeholders), web "Final evaluation"
  screen fed by measured outputs, defense guide, final audit.

## Not done (exact dependency)
* B5/B6/B7 and notebook 09: Hugging Face weights are served from `*.hf.co` (us.aws.cdn.hf.co, cas-server.xethub.hf.co), refused by the
  proxy even after huggingface.co was allowed. Run notebook 11 on Colab, or allow `*.hf.co` and run
  `python experiments/advanced/encoder_baselines.py --method nli|frozen_head` and `llm_judge.py --family qwen_small_cpu`.
* E6 (notebook 10): GPU + Hub.
* Public release: requires the authors' authorisation.
