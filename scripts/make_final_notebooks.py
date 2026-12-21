#!/usr/bin/env python3
"""Generate notebooks 11-15 of the final campaign. 11 needs the Hugging Face Hub (Colab GPU); 12-15 run on CPU and
are executed in the build environment by scripts/run_notebooks.py (outputs are the actual execution outputs)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def nb(cells, gpu=False):
    return {"cells": [{"cell_type": t, "metadata": {}, "source": s,
                       **({"outputs": [], "execution_count": None} if t == "code" else {})} for t, s in cells],
            "metadata": {**({"accelerator": "GPU"} if gpu else {}), "colab": {"provenance": []},
                         "kernelspec": {"display_name": "Python 3", "name": "python3"}},
            "nbformat": 4, "nbformat_minor": 5}


HEADER = """| | |
|---|---|
| **Objective** | {obj} |
| **Dependencies** | {dep} |
| **CPU/GPU** | {hw} |
| **Inputs (provenance)** | {inp} |
| **Outputs** | {out} |
| **Status** | {status} |

Reproduce: run all cells top to bottom (Colab: *Runtime → Run all*). The setup cell works in a local clone
(`notebooks/` as working directory) and on Colab (clone via `GRAPHORACLE_REPO_URL`, or upload `graphoracle-ai.zip`)."""

SETUP = '''import os, sys, subprocess, json, platform, datetime
from pathlib import Path
if Path.cwd().name == "notebooks":
    os.chdir("..")
elif not Path("campaign").exists():           # Google Colab
    if Path("/content/graphoracle-ai.zip").exists() and not Path("/content/graphoracle-ai").exists():
        subprocess.run(["unzip", "-q", "/content/graphoracle-ai.zip", "-d", "/content"], check=True)
    if not Path("/content/graphoracle-ai").exists():
        url = os.environ.get("GRAPHORACLE_REPO_URL", "")
        assert url, "Set GRAPHORACLE_REPO_URL or upload graphoracle-ai.zip to /content"
        subprocess.run(["git", "clone", url, "/content/graphoracle-ai"], check=True)
    os.chdir("/content/graphoracle-ai")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements.txt"], check=True)
ROOT = Path.cwd()
sys.path[:0] = [str(ROOT / p) for p in ("java-analyzer", "decision-engine", "experiments", "campaign/experiments")]
print("repository:", ROOT, "| python", platform.python_version(), "|", datetime.datetime.utcnow().isoformat() + "Z")'''


def run(script):
    return f'''r = subprocess.run([sys.executable, "{script}"], capture_output=True, text=True)
print(r.stdout[-6000:]); print(r.stderr[-2000:]); assert r.returncode == 0'''


def copy(src, dst):
    return f'''import shutil
dst = ROOT / "{dst}"; dst.mkdir(parents=True, exist_ok=True)
for f in (ROOT / "{src}").iterdir():
    if f.is_file(): shutil.copy2(f, dst / f.name)
(dst / "MANIFEST.json").write_text(json.dumps({{"source": "{src}", "files": sorted(p.name for p in dst.iterdir() if p.name != "MANIFEST.json"),
    "generated": datetime.datetime.utcnow().isoformat() + "Z"}}, indent=1))
print(sorted(p.name for p in dst.iterdir()))'''


NB = {}
NB["11_advanced_llm_judges.ipynb"] = nb([
    ("markdown", "# 11 — Advanced intelligent competitors: encoder (B5), NLI (B6), open-weight LLM judges (B7)\n" + HEADER.format(
        obj="Score GO-D4J (development) and E5 (confirmatory) with the frozen competitor protocol "
            "`campaign/preregistration/F_advanced_benchmark.md`; then run the comparative harness.",
        dep="transformers 4.46.3, accelerate 1.1.1, bitsandbytes 0.44.1, sentence-transformers 3.3.1, scikit-learn",
        hw="GPU required for B7 (T4 ≥ 16 GB works in 4-bit; L4/A100 faster). B5/B6 run on T4 in minutes.",
        inp="datasets/processed/lang (GO-D4J), datasets/processed_e5/{cli,csv,codec}; models from the Hugging Face Hub (ids fixed in the protocol)",
        out="results/advanced_comparisons/<B5|B6|B7 tag>/{e5_predictions.csv, dev_*.csv, raw_responses_*.jsonl, RUN_INFO.json}; "
            "campaign/results/EXP-F-01 (comparison)",
        status="**PREPARED — NOT EXECUTED.** The build environment cannot reach huggingface.co (HTTP 403). No number from "
               "this notebook is reported until it has run with `backend: hf`.")),
    ("code", SETUP),
    ("code", '''subprocess.run([sys.executable, "-m", "pip", "install", "-q", "transformers==4.46.3", "accelerate==1.1.1",
                "bitsandbytes==0.44.1", "sentence-transformers==3.3.1"], check=True)
import torch; print("GPU:", torch.cuda.get_device_name(0) if torch.cuda.is_available() else None)'''),
    ("markdown", "## Checkpointing\nEach competitor writes its own folder; a folder with a complete `RUN_INFO.json` is skipped on re-run, "
                 "so an interrupted session continues where it stopped."),
    ("code", '''def done(tag):
    f = ROOT / "results/advanced_comparisons" / tag / "RUN_INFO.json"
    return f.exists() and json.loads(f.read_text()).get("backend") == "hf" and not json.loads(f.read_text()).get("limited_debug_run")
JOBS = [("B5_encoder_frozen_head", ["experiments/advanced/encoder_baselines.py", "--method", "frozen_head"]),
        ("B6_nli", ["experiments/advanced/encoder_baselines.py", "--method", "nli"]),
        ("B5_encoder_finetuned", ["experiments/advanced/encoder_baselines.py", "--method", "finetuned"]),
        ("B7_judge_qwen", ["experiments/advanced/llm_judge.py", "--family", "qwen"]),
        ("B7_judge_deepseek", ["experiments/advanced/llm_judge.py", "--family", "deepseek"]),
        ("B7_judge_granite", ["experiments/advanced/llm_judge.py", "--family", "granite"])]
for tag, cmd in JOBS:
    if done(tag):
        print("skip (complete):", tag); continue
    print("running", tag); r = subprocess.run([sys.executable] + cmd)
    print(tag, "exit", r.returncode)
    import gc; gc.collect(); torch.cuda.empty_cache()'''),
    ("code", run("campaign/experiments/exp_final_benchmark.py")),
    ("code", run("campaign/experiments/make_final_figures.py")),
    ("code", '''subprocess.run([sys.executable, "scripts/export_colab_results.py", "--areas", "advanced_comparisons", "llm_judges"], check=True)'''),
], gpu=True)

NB["12_genuine_invalid_oracle_analysis.ipynb"] = nb([
    ("markdown", "# 12 — Genuine LLM-generated invalid oracles\n" + HEADER.format(
        obj="Minority-class analysis of genuinely LLM-generated oracles (E3 Lang, E3b Math; E6 when generated): "
            "invalid recall with exact intervals, every invalid oracle listed, every exclusion logged.",
        dep="numpy, pandas, scipy (requirements.txt)", hw="CPU, < 1 min",
        inp="datasets/processed/llm_lang_v2, llm_math_v2 (tests generated by Claude Opus 5.5, k = 1; differential execution on Defects4J); "
            "results/genuine_llm_generation/processed/* (E6, if notebook 10 was run)",
        out="campaign/results/EXP-F-02/*.csv → results/genuine_llm_generation/analysis/",
        status="Executed in the build environment on E3/E3b. E6 not generated (Hugging Face Hub unreachable).")),
    ("code", SETUP),
    ("code", run("campaign/experiments/exp_final_genuine.py")),
    ("code", '''import pandas as pd
display(pd.read_csv(ROOT / "campaign/results/EXP-F-02/genuine_summary.csv")[["population", "method", "n", "n_invalid",
        "invalid_not_accepted", "recall_CI95", "FR", "HRR", "bug_revealing_preserved", "auto_bug_detection", "FAR_estimable"]])
display(pd.read_csv(ROOT / "campaign/results/EXP-F-02/genuine_invalid_oracles.csv"))'''),
    ("markdown", "**Reading.** With one invalid oracle per population, recall intervals span almost [0, 1]: these populations "
                 "speak to false rejection, workload and preservation of bug-revealing tests, not to FAR."),
    ("code", copy("campaign/results/EXP-F-02", "results/genuine_llm_generation/analysis")),
])

NB["13_cost_sensitive_superiority.ipynb"] = nb([
    ("markdown", "# 13 — Cost-sensitive conditional advantage\n" + HEADER.format(
        obj="J = c_FA·N_FA + c_FR·N_FR + c_HR·N_HR with hypothetical costs; break-even boundaries, regime map, "
            "bug-cluster bootstrap of ΔJ, review-budget curves, and the comparative table on E5.",
        dep="numpy, pandas, matplotlib", hw="CPU, ≈ 5 min (bootstrap)",
        inp="campaign/results/EXP-S3-05/e5_predictions.csv.gz (write-once predictions of the frozen configurations)",
        out="campaign/results/EXP-S4-01, EXP-F-01 → results/statistical_analysis/",
        status="Executed in the build environment. Competitor rows appear only once notebook 11 has run.")),
    ("code", SETUP),
    ("code", run("campaign/experiments/exp_s4_cost.py")),
    ("code", run("campaign/experiments/exp_final_benchmark.py")),
    ("code", '''import pandas as pd
display(pd.read_csv(ROOT / "campaign/results/EXP-S4-01/break_even.csv"))
display(pd.read_csv(ROOT / "campaign/results/EXP-S4-01/cost_difference_ci.csv"))'''),
    ("code", copy("campaign/results/EXP-S4-01", "results/statistical_analysis/cost") + "\n" +
     copy("campaign/results/EXP-F-01", "results/statistical_analysis/benchmark").replace("import shutil\n", "")),
])

NB["14_publication_figures_and_tables.ipynb"] = nb([
    ("markdown", "# 14 — Publication figures and tables\n" + HEADER.format(
        obj="Regenerate every campaign figure of the manuscript from stored results.",
        dep="matplotlib, numpy, pandas", hw="CPU, < 1 min",
        inp="campaign/results/EXP-S4-01, EXP-S3-05 (and competitor predictions if present)",
        out="paper/figures/{cost_regimes,cost_surface3d,cost_budget,e5_risk_coverage}.pdf → results/publication_figures/",
        status="Executed in the build environment.")),
    ("code", SETUP),
    ("code", run("campaign/experiments/make_cost_figures.py")),
    ("code", run("campaign/experiments/make_final_figures.py")),
    ("code", '''import shutil
dst = ROOT / "results/publication_figures"; dst.mkdir(parents=True, exist_ok=True)
for f in (ROOT / "paper/figures").glob("*.pdf"): shutil.copy2(f, dst / f.name)
print(sorted(p.name for p in dst.iterdir()))'''),
])

NB["15_complete_reproducibility_pipeline.ipynb"] = nb([
    ("markdown", "# 15 — Complete reproducibility pipeline\n" + HEADER.format(
        obj="Verify checksums of frozen models and datasets, run the unit tests, and re-run every CPU experiment of "
            "the final campaign in dependency order (`make reproduce-final`).",
        dep="requirements.lock; JDK 8 + Defects4J only for dataset rebuilding (not needed to reproduce the analyses)",
        hw="CPU, ≈ 15 min (analyses); dataset rebuild from Defects4J ≈ hours (optional, `make datasets`)",
        inp="committed datasets and frozen model files", out="campaign/results/*, results/*",
        status="Executed in the build environment (analysis tier). GPU tier = notebooks 09, 10, 11.")),
    ("code", SETUP),
    ("code", '''import hashlib
for m in ["models/tier1_b7_full.pkl", "campaign/models/candidate_F_simplex.pkl", "campaign/models/candidate_S3_text_soeg_exec.pkl"]:
    print(hashlib.sha256((ROOT / m).read_bytes()).hexdigest()[:16], m)
print(json.loads((ROOT / "campaign/models/FROZEN_S3.json").read_text())["candidate_S3"].get("sha256", "")[:16], "(registered S3)")'''),
    ("code", '''r = subprocess.run([sys.executable, "-m", "pytest", "-q", "java-analyzer/tests", "datasets/adapters/gitbug_java/tests",
                    "tests/test_llm_judge_parsing.py"], capture_output=True, text=True)
print(r.stdout[-1500:]); assert r.returncode == 0'''),
    ("code", '''for s in ["campaign/experiments/exp_s4_cost.py", "campaign/experiments/exp_final_benchmark.py",
          "campaign/experiments/exp_final_genuine.py", "campaign/experiments/make_cost_figures.py",
          "campaign/experiments/make_final_figures.py"]:
    r = subprocess.run([sys.executable, s], capture_output=True, text=True); print("OK " if r.returncode == 0 else "FAIL", s)
    assert r.returncode == 0, r.stderr[-1500:]'''),
    ("markdown", "Seed sensitivity (`exp_s4_stats.py`, ≈ 40 min) is not re-run here by default; set `RUN_SLOW = True`."),
    ("code", '''RUN_SLOW = False
if RUN_SLOW:
    subprocess.run([sys.executable, "campaign/experiments/exp_s4_stats.py"], check=True)'''),
])

for name, d in NB.items():
    (ROOT / "notebooks" / name).write_text(json.dumps(d, indent=1))
    print("written", name)
