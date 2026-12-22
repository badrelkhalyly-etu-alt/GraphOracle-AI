# Single authorised Colab campaign — exact procedure

Scope: notebooks **11** (competitors B5–B7), **10** (E6: 102 prompts × 3 families × k = 1 = 306 classes) and **09**
(semantic encoder channel, development only). Everything is frozen: protocol tags `benchmark-protocol-frozen`,
`protocol-amendment-A1`, repository tag `final-campaign-v2`. Do not edit code between runs; do not re-run a completed
notebook to "improve" a result. One run per notebook.

## 0. Prepare (5 min)
1. Colab Pro, **Runtime → Change runtime type → GPU: L4** (A100 also fine; T4 is enough for 09 and B5/B6 but not for E6).
2. Download `graphoracle-ai.zip` (git archive of the frozen tag) to your computer.
3. In Colab, open the notebook: **File → Upload notebook** → `graphoracle-ai/notebooks/11_advanced_llm_judges.ipynb`
   (unzip locally first), *or* after publication use the README "Open in Colab" badge.
4. **Files panel (left) → Upload** `graphoracle-ai.zip` into `/content/`. Leave `GRAPHORACLE_REPO_URL = ""`.
   (After publication: set `GRAPHORACLE_REPO_URL` to the real URL and `GRAPHORACLE_REVISION` to the release tag instead.)

## 1. Run notebook 11 (≈ 2–3 h on L4)
* **Runtime → Run all.** The first run installs `torch==2.5.1` and **restarts the runtime once** (expected): run all again.
* Accept the Google Drive mount (checkpoints go to `MyDrive/graphoracle_ckpt/`).
* If the session drops: reconnect, upload the ZIP again if `/content` was wiped, **Run all**; completed competitors are
  skipped and judges resume from their last saved response.
* At the end the browser downloads `colab_11_competitors_<UTC>.zip` (a copy also stays in Drive).

## 2. Run notebook 10 (≈ 4–5 h: generation on GPU, then execution on CPU)
* Requires ≥ 22 GB VRAM (the notebook stops on smaller GPUs). Same steps: upload ZIP, Run all, accept the restart once.
* Toolchain (JDK 8, Defects4J metadata, Commons repositories, JaCoCo) is installed from GitHub automatically.
* Interruptions: generation resumes per prompt; execution resumes per bug.
* Downloads `colab_10_e6_<UTC>.zip` (generated Java classes, raw responses, manifests, per-bug execution records,
  exclusion logs, analysis).

## 3. Run notebook 09 (≈ 15 min, T4 sufficient)
* Downloads `colab_09_semantic_encoder_<UTC>.zip`.

## 4. Send back
Send the three `colab_*.zip` archives (or place them in the chat). They are imported with
`python scripts/import_colab_results.py <zip>` (sha256 verified, path whitelist), then `make reproduce-final`
regenerates every table and figure; only the RQ5 and E6 paragraphs of the paper change.

## What must not happen
* No manual editing of generated Java tests or judge responses; no selection of completions; no second sampling.
* No change of thresholds or models after seeing E5 or E6 labels.
* A run interrupted and resumed is fine; a run deleted and started again because of its results is not.
