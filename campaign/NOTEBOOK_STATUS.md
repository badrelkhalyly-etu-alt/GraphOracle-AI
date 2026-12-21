# Notebook status (campaign)

| notebook | status |
|---|---|
| 01–08 | executed successfully |
| 09_semantic_encoder_colab | **prepared, not executed** (S3: Colab Pro pathway, pinned versions, UniXcoder / CodeT5+ encoder channel, NLI + code-encoder probe channel for requirement entailment, contradiction, expected-value compatibility and code–documentation alignment; writes EXECUTED.json with the runtime when actually run). A dry-run with random embeddings validated the code path only — it is not a semantic-model result and is not reported. |
| 10_open_weight_llm_generation_colab | **prepared, not executed** (S3: fixed budget of 112 prompts × 3 families × k = 1, 5 projects; pre-registered in preregistration/E6_llm_generation.md). Blocked by unavailable model hubs here. |
