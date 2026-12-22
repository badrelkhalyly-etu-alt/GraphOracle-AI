#!/usr/bin/env python3
"""Risk-coverage figure on the confirmatory corpus E5 (frozen predictions of EXP-S3-05) with competitor curves added
automatically when notebook outputs exist (results/advanced_comparisons/<tag>/e5_predictions.csv with a valid
RUN_INFO.json). Writes results/publication_figures/e5_risk_coverage.pdf."""
import json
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
D = pd.read_csv(ROOT / "campaign/results/EXP-S3-05/e5_predictions.csv.gz")
y = D.y.values
CURVES = {"concatenated verifier": (D.p_v1_B7_full.values, "#4C72B0", "-"),
          "late-fusion verifier": (D.p_S2_F_simplex.values, "#55A868", "--"),
          "semantic-evidence verifier": (D.p_S3_candidate.values, "#DD8452", "-.")}
for tag, lab, col in (("B5_encoder_frozen_head", "code encoder + head", "#8172B3"), ("B6_nli", "NLI entailment", "#937860"),
                      ("B7_judge_qwen", "LLM judge (Qwen2.5-Coder)", "#DA8BC3")):
    f = ROOT / "results/advanced_comparisons" / tag / "e5_predictions.csv"
    ri = f.parent / "RUN_INFO.json"
    if f.exists() and ri.exists() and json.loads(ri.read_text()).get("backend") == "hf":
        C = pd.read_csv(f).set_index("instance_id").reindex(D.instance_id)
        CURVES[lab] = (C.p_valid.values, col, ":")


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
        axs[0].plot(c, r, color=col, ls=ls, lw=1.4, label=lab)
        axs[1].plot(c, fa, color=col, ls=ls, lw=1.4, label=lab)
    red = D.exec_buggy.isin(["F", "E"]).values
    pf_err = np.mean(np.where(red, 0, 1) != y)
    axs[0].plot(1.0, pf_err, marker="X", color="#4D4D4D", ls="none", ms=7, mec="black", mew=0.5)
    axs[0].annotate("pass/fail", (1.0, pf_err), xytext=(0.72, 0.36), fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.6))
    axs[1].plot(1.0, np.sum((~red) & (y == 0)) / (y == 0).sum(), marker="X", color="#4D4D4D", ls="none", ms=7,
                mec="black", mew=0.5)
    for ax in axs:
        ax.axvline(0.40, color="#9E9E9E", lw=0.8, ls=":")
        ax.set_xlabel("decision coverage")
        ax.margins(0.03)
    axs[0].set_ylabel("selective risk"); axs[1].set_ylabel("FAR (of all invalid)")
    axs[0].set_title("Risk among automatic decisions"); axs[1].set_title("Unsafe acceptances (primary endpoint at 0.40)")
    h, l = axs[0].get_legend_handles_labels()
    f.legend(h, l, loc="lower center", ncol=min(4, len(l)), bbox_to_anchor=(0.5, -0.03))
    for a, t in zip(axs, "ab"):
        a.text(-0.2, 1.05, t, transform=a.transAxes, fontweight="bold", fontsize=10)
    f.tight_layout(rect=(0, 0.09, 1, 1))
    f.savefig(FIG / "e5_risk_coverage.pdf")
    return f


if __name__ == "__main__":
    fig(); print("written e5_risk_coverage.pdf with", list(CURVES))
