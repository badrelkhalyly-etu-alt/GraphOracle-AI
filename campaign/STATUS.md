# Campaign status — final consolidation (2026-12-22)

* Pretrained competitors executed on CPU with pinned Hugging Face revisions: UniXcoder head, DeBERTa-v3 NLI, Qwen2.5-Coder-1.5B judge (GGUF).
* Three development cycles completed (audit → RAC channel → cost-aware rule → ablation); RAC-augmented verifier frozen (tag `cycles-frozen`).
* New pre-registered confirmatory corpus on unseen projects (Gson, Jackson-Core, Commons Compress) built (tag `e7-built`), scored once.
* Outcome: SEV confirmed against filtering on both corpora and against pretrained competitors on review/ranking/cost; RAC and the Bayes rule not confirmed (not retained).
* Manuscript kept outside the repository; web app, cards, README updated.
* Remaining GPU work (Colab): fine-tuned encoder, 7B judges, open-weight generation study (notebooks 10–11).
* Push to GitHub: write access verified (dry run); awaiting the authors' approval; history to be rewritten (manuscript removed, project identity, descriptive messages) before the push.
