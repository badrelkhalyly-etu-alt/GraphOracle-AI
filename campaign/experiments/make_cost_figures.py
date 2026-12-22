#!/usr/bin/env python3
"""Figures for EXP-S4-01 (cost-sensitive conditional advantage on the fresh confirmatory corpus).
Plain matplotlib; writes vector PDFs to results/publication_figures/. All cost coefficients are hypothetical (c_HR = 1)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import ListedColormap, BoundaryNorm  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
R = ROOT / "campaign/results/EXP-S4-01"
FIG = ROOT / "results/publication_figures"
FIG.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9, "legend.fontsize": 8,
                     "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.spines.top": False,
                     "axes.spines.right": False, "pdf.fonttype": 42, "savefig.bbox": "tight",
                     "axes.titlelocation": "left", "legend.frameon": False})
T = pd.read_csv(R / "policy_counts.csv").set_index("policy")
g = np.logspace(-1, 2, 61)
CFA, CFR = np.meshgrid(g, g, indexing="ij")
NAMES = ["PF", "RR", "PF+R", "CV-tau", "LFV-tau", "SEV-tau"]
LABEL = {"PF": "pass/fail", "RR": "retain + review all", "PF+R": "pass/fail + review red",
         "CV-tau": "concatenated verifier", "LFV-tau": "late-fusion verifier", "SEV-tau": "semantic-evidence verifier"}
COL = {"PF": "#8C8C8C", "RR": "#D9D9D9", "PF+R": "#BDBDBD", "CV-tau": "#4C72B0", "LFV-tau": "#55A868",
       "SEV-tau": "#DD8452"}


def fig_regimes():
    J = np.stack([CFA * T.loc[k, "FA"] + CFR * T.loc[k, "FR"] + T.loc[k, "HR"] for k in NAMES])
    reg = J.argmin(0)
    present = sorted(set(reg.ravel()))
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.0))
    ax = axs[0]
    cmap = ListedColormap([COL[NAMES[i]] for i in range(len(NAMES))])
    ax.pcolormesh(g, g, reg.T, cmap=cmap, norm=BoundaryNorm(np.arange(-0.5, len(NAMES)), len(NAMES)), shading="nearest")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("cost of a false acceptance $c_{FA}$ / $c_{HR}$")
    ax.set_ylabel("cost of a false rejection $c_{FR}$ / $c_{HR}$")
    ax.set_title("Cost-optimal policy (hypothetical costs)")
    SHORT = {"PF": "pass/fail", "PF+R": "pass/fail\n+ review red", "CV-tau": "concat.\nverifier",
             "SEV-tau": "semantic-\nevidence\nverifier", "LFV-tau": "late-fusion", "RR": "review all"}
    POS = {"PF": (0.6, 0.4), "PF+R": (0.45, 12), "SEV-tau": (5.6, 12), "CV-tau": (42, 12), "LFV-tau": None, "RR": None}
    for i in present:
        if POS[NAMES[i]] is None:
            continue
        ax.text(*POS[NAMES[i]], SHORT[NAMES[i]], ha="center", va="center", fontsize=7,
                color="white" if NAMES[i] in ("CV-tau",) else "black")
    # analytic break-even: semantic-evidence verifier vs pass/fail and vs concatenated verifier
    x = g
    yb = (148 - 15 * x) / 52
    ok = yb > 0
    ax.plot(x[ok], yb[ok], color="black", lw=1.0, ls="--")
    ax.axvline(53 / 3, color="black", lw=1.0, ls=":")
    ax.set_xlim(g[0], g[-1]); ax.set_ylim(g[0], g[-1])
    ax.text(0.12, 3.6, "15$c_{FA}$+52$c_{FR}$=148$c_{HR}$", fontsize=7)
    ax.text(19, 0.13, "$c_{FA}$=17.7$c_{HR}$", fontsize=7, color="white")
    ax = axs[1]
    p = np.load(R / "prob_advantage_SEV-tau_vs_PF.npy")
    cs = ax.contourf(g, g, p.T, levels=[0, 0.05, 0.5, 0.95, 1.0], colors=["#F2F2F2", "#C6DBEF", "#6BAED6", "#2171B5"])
    ax.contour(g, g, p.T, levels=[0.5], colors="black", linewidths=1.0, linestyles="--")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("cost of a false acceptance $c_{FA}$ / $c_{HR}$")
    ax.set_title("P(verifier cheaper than pass/fail)")
    cb = fig.colorbar(cs, ax=ax, ticks=[0, 0.05, 0.5, 0.95, 1.0])
    cb.set_label("bootstrap probability")
    cb.ax.tick_params(labelsize=7)
    for a, l in zip(axs, "ab"):
        a.text(-0.2, 1.03, l, transform=a.transAxes, fontweight="bold", fontsize=10)
    fig.tight_layout()
    fig.savefig(FIG / "cost_regimes.pdf")
    return fig


def fig_surface():
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    a, b = T.loc["SEV-tau"], T.loc["PF"]
    dJ = (CFA * (a.FA - b.FA) + CFR * (a.FR - b.FR) + (a.HR - b.HR)) / a.n
    fig = plt.figure(figsize=(3.5, 3.1))
    ax = fig.add_subplot(111, projection="3d")
    LX, LY = np.log10(CFA), np.log10(CFR)
    from matplotlib.colors import TwoSlopeNorm
    norm = TwoSlopeNorm(vmin=dJ.min(), vcenter=0.0, vmax=max(dJ.max(), 1e-6))
    ax.plot_surface(LX, LY, dJ, facecolors=plt.cm.RdBu_r(norm(dJ)), linewidth=0, antialiased=True, shade=False)
    ax.contour(LX, LY, dJ, levels=[0], colors="black", linewidths=1.5, offset=dJ.min())
    ax.set_xlabel("log$_{10}$ $c_{FA}$/$c_{HR}$", fontsize=7, labelpad=-2)
    ax.set_ylabel("log$_{10}$ $c_{FR}$/$c_{HR}$", fontsize=7, labelpad=-2)
    ax.set_zlabel("$\\Delta J$ per oracle", fontsize=7, labelpad=-2)
    ax.tick_params(labelsize=6, pad=-2)
    ax.set_title("Cost difference, semantic-evidence verifier\nminus pass/fail (below 0: verifier cheaper)", fontsize=8)
    ax.view_init(elev=24, azim=-125)
    fig.savefig(FIG / "cost_surface3d.pdf")
    return fig


def fig_budget():
    S = pd.read_csv(R / "budget_sweep.csv")
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.0), sharex=True)
    st = {"CV": ("concatenated verifier", "#4C72B0", "-"), "LFV": ("late-fusion verifier", "#55A868", "--"),
          "SEV": ("semantic-evidence verifier", "#DD8452", "-."), "PF+review": ("pass/fail + review", "#7F7F7F", ":")}
    for c, (lab, col, ls) in st.items():
        s = S[S.config == c].sort_values("budget")
        axs[0].plot(s.HR / s.n, s.FA, color=col, ls=ls, lw=1.4, label=lab)
        axs[1].plot(s.HR / s.n, s.FR, color=col, ls=ls, lw=1.4, label=lab)
    pts = {"SEV-tau": ("o", "#DD8452"), "CV-tau": ("s", "#4C72B0"), "LFV-tau": ("^", "#55A868"),
           "PF": ("X", "#4D4D4D"), "PF+R": ("P", "#4D4D4D")}
    for k, (mk, col) in pts.items():
        r = T.loc[k]
        for ax, met in zip(axs, ("FA", "FR")):
            ax.plot(r.HR / r.n, r[met], marker=mk, color=col, ls="none", ms=6, mec="black", mew=0.5)
    axs[0].set_ylabel("false acceptances (of 89 invalid)")
    axs[1].set_ylabel("false rejections (of 121 valid)")
    for ax in axs:
        ax.set_xlabel("human-review share")
        ax.margins(0.04)
    axs[0].set_title("Unsafe acceptances vs review budget")
    axs[1].set_title("Lost valid oracles vs review budget")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=4, fontsize=7, bbox_to_anchor=(0.5, -0.02))
    axs[1].annotate("pass/fail", (0.0, T.loc["PF", "FR"]), xytext=(0.12, 46), fontsize=7,
                    arrowprops=dict(arrowstyle="-", lw=0.6))
    axs[1].annotate("operating point,\nsemantic-evidence verifier", (T.loc["SEV-tau", "HR"] / 210, 0),
                    xytext=(0.35, 20), fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.6))
    for a, l in zip(axs, "ab"):
        a.text(-0.18, 1.03, l, transform=a.transAxes, fontweight="bold", fontsize=10)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(FIG / "cost_budget.pdf")
    return fig


if __name__ == "__main__":
    fig_regimes(); fig_surface(); fig_budget()
    print("written", [p.name for p in FIG.glob("cost_*.pdf")])
