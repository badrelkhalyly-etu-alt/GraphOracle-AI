#!/usr/bin/env python3
"""Risk-coverage figure on the confirmatory corpus E5 (frozen predictions of EXP-S3-05) with competitor curves added
automatically when notebook outputs exist (results/advanced_comparisons/<tag>/e5_predictions.csv with a valid
RUN_INFO.json). Writes results/publication_figures/e5_risk_coverage.pdf."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FIG = ROOT / "results/publication_figures"
plt.rcParams.update({"font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9, "legend.fontsize": 7,
                     "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.spines.top": False,
                     "axes.spines.right": False, "pdf.fonttype": 42, "savefig.bbox": "tight",
                     "axes.titlelocation": "left", "legend.frameon": False})
POP = sys.argv[1] if len(sys.argv) > 1 else "e5"
D = pd.read_csv({"e5": ROOT / "campaign/results/EXP-E5-RAC/e5_predictions_with_rac.csv.gz",
                 "e7": ROOT / "campaign/results/EXP-E7-00/e7_predictions.csv.gz"}[POP])
y = D.y.values
CURVES = {"GraphOracle-AI (SEV)": (D.p_S3_candidate.values, "#C44E00", "-"),
          "GraphOracle-AI, concatenated": (D.p_v1_B7_full.values, "#4C72B0", "--")}
for tag, lab, col, ls in (("B5_encoder_finetuned", "UniXcoder fine-tuned", "#8172B3", (0, (3, 1, 1, 1))),
                          ("B6_nli", "DeBERTa-v3 NLI", "#937860", (0, (1, 1))),
                          ("B7_judge_qwen", "Qwen2.5-Coder-7B judge", "#B8A000", (0, (2, 2, 6, 2))),
                          ("B7_judge_deepseek", "DeepSeek-Coder-6.7B judge", "#2CA02C", (0, (6, 2))),
                          ("B7_judge_granite", "Granite-8B-Code judge", "#7F7F7F", (0, (1, 2, 4, 2)))):
    f = ROOT / "results/advanced_comparisons" / tag / f"{POP}_predictions.csv"
    ri = f.parent / "RUN_INFO.json"
    if f.exists() and ri.exists() and json.loads(ri.read_text()).get("backend") == "hf":
        C = pd.read_csv(f).set_index("instance_id").reindex(D.instance_id)
        CURVES[lab] = (C.p_valid.values, col, ls)


def rc(p):
    conf = np.maximum(p, 1 - p); o = np.argsort(-conf, kind="stable")
    err = ((p[o] >= 0.5).astype(int) != y[o]).astype(float)
    fa = ((p[o] >= 0.5) & (y[o] == 0)).astype(float)
    k = np.arange(1, len(p) + 1)
    return k / len(p), np.cumsum(err) / k, np.cumsum(fa) / max(1, (y == 0).sum())


def fig():
    f, axs = plt.subplots(1, 2, figsize=(7.2, 2.8))
    for lab, (p, col, ls) in CURVES.items():
        c, r, fa = rc(p)
        axs[0].plot(c, r, color=col, ls=ls, lw=2.0 if "SEV" in lab else 1.2, label=lab)
        axs[1].plot(c, fa, color=col, ls=ls, lw=2.0 if "SEV" in lab else 1.2, label=lab)
    red = D.exec_buggy.isin(["F", "E"]).values
    pf_err = np.mean(np.where(red, 0, 1) != y)
    axs[0].plot(1.0, pf_err, marker="X", color="#4D4D4D", ls="none", ms=7, mec="black", mew=0.5)
    axs[0].annotate("pass/fail", (1.0, pf_err), xytext=(0.62, 0.62), fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.6))
    axs[1].plot(1.0, np.sum((~red) & (y == 0)) / (y == 0).sum(), marker="X", color="#4D4D4D", ls="none", ms=7,
                mec="black", mew=0.5)
    for ax in axs:
        ax.axvline(0.40, color="#9E9E9E", lw=0.8, ls=":")
        ax.set_xlabel("decision coverage")
        ax.margins(0.03)
    axs[0].set_ylabel("selective risk"); axs[1].set_ylabel("FAR (of all invalid)")
    corp = {"e5": "Commons cross-project benchmark (CLI, CSV, Codec)", "e7": "Unseen-ecosystem validation (Gson, Jackson-Core, Compress)"}[POP]
    axs[0].set_title("Risk among automatic decisions"); axs[1].set_title("Unsafe acceptances")
    f.suptitle(corp, fontsize=9, x=0.02, ha="left", y=1.02)
    h, l = axs[0].get_legend_handles_labels()
    f.legend(h, l, loc="lower center", ncol=min(4, len(l)), bbox_to_anchor=(0.5, -0.03))
    for a, t in zip(axs, "ab"):
        a.text(-0.2, 1.05, t, transform=a.transAxes, fontweight="bold", fontsize=10)
    f.tight_layout(rect=(0, 0.09, 1, 1))
    f.savefig(FIG / f"{POP}_risk_coverage.pdf")
    return f


if __name__ == "__main__":
    fig(); print(f"written {POP}_risk_coverage.pdf with", list(CURVES))
