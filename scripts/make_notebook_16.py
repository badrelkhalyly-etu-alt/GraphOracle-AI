#!/usr/bin/env python3
"""Write notebooks/16_unixcoder_confirmatory_comparison.ipynb (no outputs: it is executed on Google Colab Pro)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REV = sys.argv[1] if len(sys.argv) > 1 else "main"

MD0 = r"""# 16 — Confirmatory comparison: fine-tuned UniXcoder vs frozen GraphOracle-AI (SEV)
> **Execution status: EXECUTED** on Google Colab Pro, Tesla T4 (14.6 GB) with High-RAM (51 GB), 2026-12-22 18:39 UTC (torch 2.5.1, transformers 4.46.3, code at commit 6b1ddbb; fine-tuning and scoring 261 s). The archive `colab_16_unixcoder_20261222T184611Z.zip` was imported with verified SHA-256 checksums, and the analysis was recomputed locally from the imported predictions with identical results.

**Purpose.** Complete the one outstanding cell of the registered competitor benchmark (amendment A3 of `campaign/preregistration/F_advanced_benchmark.md`): the fine-tuned UniXcoder classifier was scored on the Commons cross-project benchmark (CLI, CSV, Codec) but not on the unseen-ecosystem validation (Gson, Jackson-Core, Compress).

**What stays frozen.** GraphOracle-AI is not retrained, re-thresholded or re-run: its decisions come from the write-once prediction tables, and cell 3 verifies their SHA-256 before anything else runs. The competitor is trained **only** on the 803 development oracles (Commons Lang), with the procedure fixed before the run: `microsoft/unixcoder-base` at revision `5604afdc…`, seed 20261221, 3 epochs, lr 2e-5, batch 16, length 512. Its review threshold `tau_dev` is the one already chosen on the development data and stored in `RUN_INFO.json`. Nothing is fitted, tuned or selected on either evaluation population.

**Endpoints (pre-registered).** FAR at matched coverage 0.40 (primary), FAR, FRR, human-review rate, cost J(5,5), AURC, MCC; secondary (Holm family of its own): cost J at a matched human-review budget (the competitor reviews exactly as many oracles as SEV) and preservation of bug-revealing tests. Paired bug-cluster bootstrap (B = 2000, seed 20261221), 95 % CIs, Cohen's h for proportions, Holm correction, pre-registered superiority margins. Every outcome is reported: superiority, inferiority or inconclusive.

**Hardware.** Runtime › Change runtime type › **GPU** (T4 is enough; L4/A100 faster) and **High-RAM**. Fine-tuning took 251 s on an A100 for the first population; expect about 5–15 min on a T4.

**Outputs.** `results/advanced_comparisons/B5_encoder_finetuned/e7_predictions.csv` (raw predictions), `campaign/results/UNIXCODER-H2H/` (tables, figures, status) → archive `colab_16_unixcoder_<UTC>.zip` with `MANIFEST.json` and `SHA256SUMS.txt`, importable with `scripts/import_colab_results.py`."""

P1 = f'''# ---- parameters (edit only these) -------------------------------------------------------------
GRAPHORACLE_REPO_URL = "https://github.com/badrelkhalyly-etu-alt/GraphOracle-AI.git"   # "" -> use an uploaded ZIP instead
GRAPHORACLE_REVISION = "{REV}"   # published commit that contains this notebook
USE_DRIVE_CHECKPOINTS = False      # True mirrors outputs to Google Drive (some school accounts refuse the mount)
'''

P2 = r'''import os, sys, subprocess, json, platform, datetime, shutil, importlib, hashlib, random
from pathlib import Path
# parameters survive a runtime restart even if cell 1 is not run again
GRAPHORACLE_REPO_URL = globals().get("GRAPHORACLE_REPO_URL", "https://github.com/badrelkhalyly-etu-alt/GraphOracle-AI.git")
GRAPHORACLE_REVISION = globals().get("GRAPHORACLE_REVISION", "__REV__")
USE_DRIVE_CHECKPOINTS = globals().get("USE_DRIVE_CHECKPOINTS", False)
IN_COLAB = "google.colab" in sys.modules
BASE = Path("/content") if IN_COLAB else Path.cwd().parent
REPO = BASE / "graphoracle-ai"
if Path.cwd().name == "notebooks" and Path("../campaign").exists():
    REPO = Path.cwd().parent                                        # local clone
elif not REPO.exists():
    if (BASE / "graphoracle-ai.zip").exists():                      # 1) uploaded archive (git archive, prefix graphoracle-ai/)
        subprocess.run(["unzip", "-q", str(BASE / "graphoracle-ai.zip"), "-d", str(BASE)], check=True)
    elif GRAPHORACLE_REPO_URL:                                      # 2) GitHub at a fixed revision
        subprocess.run(["git", "clone", "-q", GRAPHORACLE_REPO_URL, str(REPO)], check=True)
        subprocess.run(["git", "-C", str(REPO), "checkout", "-q", GRAPHORACLE_REVISION], check=True)
    else:
        raise SystemExit("Upload graphoracle-ai.zip to /content (Files panel) or set GRAPHORACLE_REPO_URL.")
os.chdir(REPO)
sys.path[:0] = [str(REPO / p) for p in ("java-analyzer", "decision-engine", "experiments", "experiments/advanced",
                                         "campaign/experiments")]
# ---- pinned packages (same versions as the first population's run: torch 2.5.1, transformers 4.46.3)
PINS = ["transformers==4.46.3", "accelerate==1.1.1"]
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements.txt"] + PINS, check=True)
import torch, importlib.util
_restart = False
if not torch.__version__.startswith("2.5.1"):
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "torch==2.5.1"], check=True); _restart = True
if importlib.util.find_spec("torchvision") or importlib.util.find_spec("torchaudio"):
    # Colab's torchvision/torchaudio are built for Colab's own torch and break transformers under torch 2.5.1
    subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", "-q", "torchvision", "torchaudio"], check=True); _restart = True
if _restart:
    print("torch 2.5.1 set up -> the runtime restarts now; run all cells again (nothing is lost).")
    os.kill(os.getpid(), 9)
# ---- reproducibility: fixed seeds and deterministic kernels
SEED = 20261221
random.seed(SEED); import numpy as np; np.random.seed(SEED); torch.manual_seed(SEED); torch.cuda.manual_seed_all(SEED)
torch.backends.cudnn.deterministic = True; torch.backends.cudnn.benchmark = False
# ---- hardware: GPU required, High-RAM checked
GPU = torch.cuda.get_device_name(0) if torch.cuda.is_available() else None
VRAM_GB = torch.cuda.get_device_properties(0).total_memory / 2**30 if GPU else 0.0
RAM_GB = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30
from model_registry import REVISIONS
RUN_INFO = {"executed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(), "python": platform.python_version(),
            "torch": torch.__version__, "transformers": importlib.import_module("transformers").__version__,
            "gpu": GPU, "vram_gb": round(VRAM_GB, 1), "ram_gb": round(RAM_GB, 1), "cpu_count": os.cpu_count(),
            "repo_revision": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
                             or GRAPHORACLE_REVISION, "model_revisions": REVISIONS, "seed": SEED}
print(json.dumps(RUN_INFO, indent=1))
assert GPU, "No GPU: Runtime > Change runtime type > GPU (T4, L4 or A100)."
if RAM_GB < 20:
    print(f"WARNING: {RAM_GB:.0f} GB RAM. Enable High-RAM (Runtime > Change runtime type) to avoid an out-of-memory kill.")
assert REVISIONS.get("microsoft/unixcoder-base") == "5604afdc964f6c53782a6813140ade5216b99006", "UniXcoder revision changed"
CKPT = None
if IN_COLAB and USE_DRIVE_CHECKPOINTS:
    try:
        from google.colab import drive
        drive.mount("/content/drive"); CKPT = Path("/content/drive/MyDrive/graphoracle_ckpt"); CKPT.mkdir(parents=True, exist_ok=True)
    except Exception as e:                                          # e.g. MessageError on accounts that refuse Drive
        print("Drive not mounted, continuing without checkpoints:", type(e).__name__)
'''

P3 = r'''# ---- 3. GraphOracle-AI stays frozen: verify the write-once inputs before anything runs
FROZEN = {
 "campaign/models/FROZEN_S3.json": None,
 "campaign/results/EXP-E5-RAC/e5_predictions_with_rac.csv.gz": None,
 "campaign/results/EXP-E7-00/e7_predictions.csv.gz": None,
 "results/advanced_comparisons/B5_encoder_finetuned/e5_predictions.csv": None,
 "results/advanced_comparisons/B5_encoder_frozen_head/e7_predictions.csv": None,
}
EXPECTED = __EXPECTED__
for rel in FROZEN:
    h = hashlib.sha256(Path(rel).read_bytes()).hexdigest(); FROZEN[rel] = h
    assert h == EXPECTED[rel], f"{rel} differs from the frozen version: stop, nothing may be re-fitted"
print("frozen inputs verified:", len(FROZEN), "files")

# ---- 4. no leakage: training data = development benchmark only; evaluation instances = the registered ones
from run_experiments import load, dedupe
dev, _ = dedupe(load([Path("datasets/processed/lang")])[0])
e5, _ = dedupe(load([Path("datasets/processed_e5") / p for p in ("cli", "csv", "codec")])[0])
e7, _ = dedupe(load([Path("datasets/processed_e7") / p for p in ("gson", "jacksoncore", "compress")])[0])
ids = lambda d: {i["instance_id"] for i in d}
bugs = lambda d: {i["bug"] for i in d}
import pandas as pd
reg7 = set(pd.read_csv("campaign/results/EXP-E7-00/e7_predictions.csv.gz").instance_id)
assert ids(e7) == reg7, "evaluation instances differ from the registered unseen-ecosystem population"
assert not (ids(dev) & ids(e7)) and not (bugs(dev) & bugs(e7)), "development and evaluation overlap"
assert not (ids(dev) & ids(e5)), "development and Commons benchmark overlap"
ri = json.loads(Path("results/advanced_comparisons/B5_encoder_finetuned/RUN_INFO.json").read_text())
print(f"dev {len(dev)} | Commons benchmark {len(e5)} | unseen ecosystem {len(e7)} oracles, {len(bugs(e7))} bugs"
      f" | review threshold tau_dev = {ri['tau_dev']} (chosen on development data, not refitted)")
'''

P5 = r'''# ---- 5. GPU step: retrain the fine-tuned UniXcoder on the development data only, score the unseen ecosystem once
out = Path("results/advanced_comparisons/B5_encoder_finetuned")
if (out / "e7_predictions.csv").exists():
    print("e7_predictions.csv already present: the population is scored once, the run is skipped.")
else:
    r = subprocess.run([sys.executable, "experiments/advanced/finetune_score_e7.py"], capture_output=True, text=True)
    print(r.stdout[-3000:], r.stderr[-3000:]); assert r.returncode == 0, "fine-tuning failed (see above)"
ri = json.loads((out / "RUN_INFO.json").read_text())
ri["e7_run"].update({k: RUN_INFO[k] for k in ("gpu", "vram_gb", "ram_gb", "torch", "transformers", "repo_revision", "executed_at")})
(out / "RUN_INFO.json").write_text(json.dumps(ri, indent=1))
print(json.dumps(ri["e7_run"], indent=1))
# Reproducibility check (reported, not used): the retrained model re-predicts the Commons benchmark; the benchmark keeps
# the original predictions. Decision agreement and the largest probability difference are printed above.
if CKPT: shutil.copytree(out, CKPT / out, dirs_exist_ok=True)
'''

P6 = r'''# ---- 6. Confirmatory analysis (CPU): metrics, matched coverage/budget, paired bug-cluster bootstrap, Holm
r = subprocess.run([sys.executable, "campaign/experiments/unixcoder_head_to_head.py", "--bootstrap", "2000"],
                   capture_output=True, text=True)
print(r.stdout[-4000:], r.stderr[-2000:]); assert r.returncode == 0
r = subprocess.run([sys.executable, "campaign/experiments/make_unixcoder_figures.py"], capture_output=True, text=True)
print(r.stdout[-1000:], r.stderr[-2000:]); assert r.returncode == 0
H2H = Path("campaign/results/UNIXCODER-H2H")
BT = pd.read_csv(H2H / "paired_bootstrap_holm.csv"); M = pd.read_csv(H2H / "metrics.csv")
pd.set_option("display.width", 220)
print(M[["population", "method", "FAR", "FRR", "HRR", "J(5,5)", "AURC", "MCC", "FAR@0.40", "bugrev_kept",
         "J(5,5)@budget", "bugrev_kept@budget"]].round(3).to_string(index=False))
print()
print(BT[["population", "competitor", "family", "endpoint", "SEV", "UniXcoder", "delta", "lo", "hi", "cohen_h",
          "p_holm", "verdict"]].round(3).to_string(index=False))
'''

P7 = r'''# ---- 7. Figures and a verdict read off the table (no wording is chosen by hand)
from IPython.display import Image, display
for f in ("unixcoder_effects.png", "unixcoder_risk_coverage.png"):
    display(Image(str(H2H / f), width=900))
for (pop, comp), g in BT[BT.family == "registered"].groupby(["population", "competitor"]):
    sup = g[g.verdict == "SEV superior"].endpoint.tolist(); inf = g[g.verdict == "SEV inferior"].endpoint.tolist()
    print(f"{pop} | SEV vs {comp}: superior on {sup or 'none'}; inferior on {inf or 'none'}; "
          f"inconclusive on {g[g.verdict == 'inconclusive'].endpoint.tolist() or 'none'}")
print("An inconclusive difference is not evidence of equivalence or non-inferiority.")
'''

P8 = r'''# ---- 8. One downloadable archive with SHA-256 manifest (import locally with scripts/import_colab_results.py)
json.dump({**RUN_INFO, "frozen_inputs_sha256": FROZEN}, open(H2H / "COLAB_16_RUN_INFO.json", "w"), indent=1)
r = subprocess.run([sys.executable, "scripts/export_colab_results.py", "--name", "colab_16_unixcoder", "--paths",
                    "results/advanced_comparisons/B5_encoder_finetuned", "campaign/results/UNIXCODER-H2H"],
                   capture_output=True, text=True, check=True)
print(r.stdout)
ZIP = r.stdout.strip().split()[0]
if CKPT: shutil.copy2(ZIP, CKPT / Path(ZIP).name)
if IN_COLAB:
    from google.colab import files; files.download(ZIP)
'''


def main():
    import hashlib
    exp = {rel: hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() for rel in (
        "campaign/models/FROZEN_S3.json", "campaign/results/EXP-E5-RAC/e5_predictions_with_rac.csv.gz",
        "campaign/results/EXP-E7-00/e7_predictions.csv.gz",
        "results/advanced_comparisons/B5_encoder_finetuned/e5_predictions.csv",
        "results/advanced_comparisons/B5_encoder_frozen_head/e7_predictions.csv")}
    global P2
    P2 = P2.replace("__REV__", REV)
    p3 = P3.replace("__EXPECTED__", json.dumps(exp, indent=1))
    cells = [("markdown", MD0), ("code", P1), ("code", P2), ("code", p3), ("code", P5), ("code", P6), ("code", P7),
             ("code", P8)]
    nb = {"cells": [], "metadata": {"accelerator": "GPU", "colab": {"gpuType": "T4", "machine_shape": "hm", "provenance": []},
                                    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                    "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    for i, (t, s) in enumerate(cells):
        c = {"cell_type": t, "id": f"c16-{i:02d}", "metadata": {}, "source": s.splitlines(keepends=True)}
        if t == "code":
            c.update({"execution_count": None, "outputs": []})
        nb["cells"].append(c)
    p = ROOT / "notebooks/16_unixcoder_confirmatory_comparison.ipynb"
    p.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n")
    print("wrote", p.relative_to(ROOT), "revision", REV)


main()
