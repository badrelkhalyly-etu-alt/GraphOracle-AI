#!/usr/bin/env python3
"""Figures for the SEV vs UniXcoder head-to-head (reads campaign/results/UNIXCODER-H2H, writes PNG + PDF there).

  unixcoder_effects.{png,pdf}        SEV minus UniXcoder on each endpoint, 95 % bug-cluster CI, Holm verdict marker
  unixcoder_risk_coverage.{png,pdf}  selective risk versus coverage for SEV and both UniXcoder competitors
Only evaluated cells are drawn; a competitor without predictions for a population is labelled "not evaluated".
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "campaign/results/UNIXCODER-H2H"
BT = pd.read_csv(OUT / "paired_bootstrap_holm.csv")
ST = json.loads((OUT / "status.json").read_text())["status"]
plt.rcParams.update({"font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
                     "legend.fontsize": 7, "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42, "savefig.dpi": 400, "savefig.bbox": "tight"})
POPS = {"e5": "Commons cross-project (CLI, CSV, Codec)", "e7": "Unseen ecosystem (Gson, Jackson-Core, Compress)"}
COMP = {"B5_encoder_frozen_head": "UniXcoder frozen + head", "B5_encoder_finetuned": "UniXcoder fine-tuned"}
COL = {"B5_encoder_frozen_head": "#8C8C8C", "B5_encoder_finetuned": "#B8860B"}
MARK = {"B5_encoder_frozen_head": "s", "B5_encoder_finetuned": "D"}
ORDER = ["FAR@0.40", "FAR", "FRR", "HRR", "J(5,5)", "AURC", "MCC", "J(5,5)@budget", "bugrev_kept@budget"]
LABEL = {"FAR@0.40": "FAR at coverage 0.40", "FAR": "False-acceptance rate", "FRR": "False-rejection rate",
         "HRR": "Human-review rate", "J(5,5)": "Cost J(5,5) per oracle", "AURC": "AURC", "MCC": "MCC",
         "J(5,5)@budget": "Cost J at matched review budget", "bugrev_kept@budget": "Bug-revealing kept, matched budget"}

# ---- 1. effect plot
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.6), sharey=True)
for ax, pop in zip(axes, POPS):
    ypos = np.arange(len(ORDER))[::-1]
    for j, tag in enumerate(COMP):
        g = BT[(BT.population == pop) & (BT.B == tag)].set_index("endpoint")
        off = 0.17 if j == 0 else -0.17
        if g.empty:
            ax.text(0.02, 0.01, f"{COMP[tag]}:\nnot evaluated yet", transform=ax.transAxes, ha="left", va="bottom",
                    color="#555555", fontsize=7)
            continue
        for e, yv in zip(ORDER, ypos):
            if e not in g.index:
                continue
            r = g.loc[e]
            # orient every effect so that negative = favours SEV
            s = -1 if r.better_if == "higher" else 1
            d, lo, hi = s * r.delta, min(s * r.lo, s * r.hi), max(s * r.lo, s * r.hi)
            filled = r.verdict.startswith("SEV")
            ax.plot([lo, hi], [yv + off] * 2, color=COL[tag], lw=1.1)
            ax.plot(d, yv + off, MARK[tag], ms=4.5, mec=COL[tag], mfc=COL[tag] if filled else "white", mew=1.1,
                    label=COMP[tag] if e == ORDER[0] or (e not in g.index) else None)
    ax.axvline(0, color="black", lw=0.6)
    ax.set_yticks(np.arange(len(ORDER))[::-1]); ax.set_yticklabels([LABEL[e] for e in ORDER])
    ax.set_title(POPS[pop], loc="left")
    ax.set_xlabel("SEV minus UniXcoder, oriented\n(left of 0 favours SEV)")
axes[0].text(0.0, -0.32, "Filled marker: Holm-significant beyond the pre-registered margin; open: not.",
             transform=axes[0].transAxes, fontsize=7, color="#444444")
h, lab = axes[0].get_legend_handles_labels()
fig.legend(h, lab, loc="upper right", frameon=False, ncol=2, bbox_to_anchor=(1.0, 1.04))
fig.tight_layout()
for ext in ("png", "pdf"):
    fig.savefig(OUT / f"unixcoder_effects.{ext}")
plt.close(fig)

# ---- 2. risk-coverage
sys.path[:0] = [str(ROOT / "campaign/experiments"), str(ROOT / "java-analyzer"), str(ROOT / "decision-engine")]
SRC = {"e5": ROOT / "campaign/results/EXP-E5-RAC/e5_predictions_with_rac.csv.gz",
       "e7": ROOT / "campaign/results/EXP-E7-00/e7_predictions.csv.gz"}
fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8), sharey=True)
for ax, pop in zip(axes, POPS):
    D = pd.read_csv(SRC[pop]); y = D.y.values
    curves = {"SEV": (D.p_S3_candidate.values, "#1F5FA8", "-")}
    for tag in COMP:
        f = ROOT / "results/advanced_comparisons" / tag / f"{pop}_predictions.csv"
        if f.exists():
            p = pd.read_csv(f).set_index("instance_id").reindex(D.instance_id).p_valid.values
            curves[COMP[tag]] = (p, COL[tag], "--" if "frozen" in tag else ":")
    for name, (p, c, ls) in curves.items():
        conf = np.maximum(p, 1 - p); o = np.argsort(-conf, kind="stable")
        err = ((p[o] >= .5).astype(int) != y[o]).astype(float)
        cov = np.arange(1, len(err) + 1) / len(err)
        ax.plot(cov, np.cumsum(err) / np.arange(1, len(err) + 1), ls, color=c, lw=1.4, label=name)
    ax.axvline(0.40, color="#999999", lw=0.6, ls="-.")
    ax.set_xlabel("Coverage (share decided automatically)"); ax.set_title(POPS[pop], loc="left")
    ax.margins(x=0.02)
axes[0].set_ylabel("Selective risk (error rate)")
h, lab = axes[0].get_legend_handles_labels()
axes[1].legend(h, lab, frameon=False, loc="center right", bbox_to_anchor=(1.0, 0.6))
fig.tight_layout()
for ext in ("png", "pdf"):
    fig.savefig(OUT / f"unixcoder_risk_coverage.{ext}")
plt.close(fig)
print("figures written to", OUT.relative_to(ROOT), "| status:", json.dumps(ST))
