#!/usr/bin/env python3
"""Figures and LaTeX tables from stored results (results/raw, results/tables)."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "decision-engine")]
from goengine import metrics as MT  # noqa: E402

RES = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "results"
FIG, TAB = RES / "figures", RES / "tables"
FIG.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.dpi": 200, "savefig.bbox": "tight"})
COL = {"B7_full": "#1b2330", "B5_text": "#24527a", "B6_graph": "#1f7a63", "A1_noCFG": "#b4432f",
       "A2_noReq": "#a77b12", "A3_noExec": "#6a3fa0", "X_execOnly": "#8a93a1", "A4_noCalib": "#c98a6b"}
LABEL = {"B1_passfail": "B1 pass/fail", "B2_coverage": "B2 coverage", "B3_mutation": "B3 mutation",
         "B4_rules": "B4 rules", "B4_rules+B1": "B4 rules+B1", "B5_text": "B5 text-only", "B6_graph": "B6 graph-only",
         "B7_full": "B7 GraphOracle", "A1_noCFG": "A1 w/o CFG", "A2_noReq": "A2 w/o requirement",
         "A3_noExec": "A3 w/o execution", "A4_noCalib": "A4 w/o calib./abst.", "X_execOnly": "X exec-only (learned)"}

oof = pd.read_csv(RES / "raw/oof_predictions.csv.gz")
summ = pd.read_csv(TAB / "summary_mean.csv").set_index("method")
sd = pd.read_csv(TAB / "summary_sd.csv").set_index("method")
o0 = oof[oof.repeat == 0]

# ---- risk-coverage
fig, ax = plt.subplots(figsize=(3.4, 2.4))
for m in ["X_execOnly", "B5_text", "B6_graph", "A1_noCFG", "B7_full"]:
    g = o0[o0.method == m]
    cov, risk = MT.risk_coverage(g.y.values, g.p_valid.values)
    ax.plot(cov, risk, color=COL[m], lw=1.8 if m == "B7_full" else 1.0, label=LABEL[m])
for m, mk in (("B1_passfail", "o"), ("B2_coverage", "s"), ("B3_mutation", "^")):
    if m in summ.index:
        ax.scatter([1.0], [summ.loc[m, "selective_risk"]], marker=mk, color="k", s=14, zorder=5, label=LABEL[m])
ax.set_xlabel("decision coverage")
ax.set_ylabel("selective risk")
ax.legend(fontsize=5.5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=3)
fig.savefig(FIG / "risk_coverage.pdf")
fig.savefig(FIG / "risk_coverage.png")

# ---- reliability
fig, axs = plt.subplots(1, 2, figsize=(3.4, 1.8), sharey=True)
for ax, m in zip(axs, ["B7_full", "A4_noCalib"]):
    g = oof[oof.method == m]
    bins = np.linspace(0, 1, 11)
    idx = np.clip(np.digitize(g.p_valid, bins) - 1, 0, 9)
    mids, obs, cnt = [], [], []
    for b in range(10):
        s = g[idx == b]
        if len(s):
            mids.append((bins[b] + bins[b + 1]) / 2)
            obs.append(s.y.mean())
            cnt.append(len(s))
    ax.plot([0, 1], [0, 1], ls="--", color="#8a93a1", lw=0.8)
    ax.scatter(mids, obs, s=np.array(cnt) / max(cnt) * 40 + 4, color=COL[m])
    ax.set_title(f"{LABEL[m]}\nECE={summ.loc[m, 'ece']:.3f}", fontsize=7)
    ax.set_xlabel("predicted P(valid)")
axs[0].set_ylabel("observed valid rate")
fig.savefig(FIG / "reliability.pdf")
fig.savefig(FIG / "reliability.png")

# ---- ablation (risk at matched coverage + AURC)
abl = ["B7_full", "A1_noCFG", "A2_noReq", "A3_noExec"]
fig, ax = plt.subplots(figsize=(3.4, 1.9))
x = np.arange(len(abl))
for j, (col, lab) in enumerate((("aurc", "AURC"), ("risk_at_cov80", "risk @ 80% cov."), ("brier", "Brier"))):
    ax.bar(x + (j - 1) * 0.26, summ.loc[abl, col], 0.26, yerr=sd.loc[abl, col], label=lab,
           color=["#1b2330", "#8a93a1", "#d6d0c2"][j], capsize=1.5, error_kw={"lw": 0.6})
ax.set_xticks(x, [LABEL[a] for a in abl], fontsize=6.5)
ax.set_ylabel("lower is better")
ax.legend(fontsize=6, frameon=False)
fig.savefig(FIG / "ablation.pdf")
fig.savefig(FIG / "ablation.png")

# ---- LaTeX tables
order = ["B1_passfail", "B2_coverage", "B3_mutation", "B4_rules", "B4_rules+B1", "X_execOnly", "B5_text",
         "B6_graph", "B7_full", "A1_noCFG", "A2_noReq", "A3_noExec", "A4_noCalib"]
order = [m for m in order if m in summ.index]


def cell(m, c, pct=False):
    v, s = summ.loc[m, c], sd.loc[m, c] if c in sd.columns else np.nan
    if pd.isna(v):
        return "--"
    return f"{v:.3f}" if pd.isna(s) or s < 5e-4 else f"{v:.3f}$\\pm${s:.3f}"


rows = []
for m in order:
    rows.append(" & ".join([LABEL[m].replace("&", "\\&"), cell(m, "decision_coverage"), cell(m, "selective_risk"),
                            cell(m, "macro_f1"), cell(m, "false_acceptance_rate"), cell(m, "false_rejection_rate"),
                            cell(m, "bug_detection_rate")]) + r" \\")
    if m in ("B4_rules+B1", "B7_full"):
        rows.append(r"\midrule")
(TAB / "main_table.tex").write_text("\n".join(rows))

prob = [m for m in ["X_execOnly", "B5_text", "B6_graph", "B7_full", "A1_noCFG", "A2_noReq", "A3_noExec", "A4_noCalib"] if m in summ.index]
rows = [" & ".join([LABEL[m], cell(m, "full_cov_accuracy"), cell(m, "risk_at_cov80"), cell(m, "risk_at_cov90"),
                    cell(m, "aurc"), cell(m, "brier"), cell(m, "ece")]) + r" \\" for m in prob]
(TAB / "prob_table.tex").write_text("\n".join(rows))
print("figures and tables written to", RES)

ext = TAB / "external_validation.csv"
if ext.exists():
    e = pd.read_csv(ext)
    rows = []
    for _, r in e.iterrows():
        f = lambda c: "--" if pd.isna(r.get(c)) else f"{r[c]:.3f}"
        ds_ = "Math (D4J)" if r.dataset.startswith("E1") else "Molinelli et al."
        rows.append(" & ".join([ds_, LABEL.get(r.method, r.method).replace("S_static_noCFG", "S static w/o CFG").replace("S_static", "S static"),
                                str(int(r.n)), f("decision_coverage"), f("selective_risk"), f("false_acceptance_rate"),
                                f("false_rejection_rate"), f("full_cov_accuracy"), f("aurc")]) + r" \\")
    (TAB / "external_table.tex").write_text("\n".join(rows))

# ---- per differential cell: what each method does with green/red, right/wrong oracles
oof["cell"] = np.where(oof.exec_buggy == "P", "green", "red") + np.where(oof.y == 1, "-valid", "-invalid")
methods_cell = ["B1_passfail", "B2_coverage", "A4_noCalib", "B7_full", "A1_noCFG"]
rows, cellstats = [], []
for c, lab in (("green-valid", "green, valid (P$\\to$P)"), ("green-invalid", "green, invalid (P$\\to$F)"),
               ("red-valid", "red, valid (F$\\to$P)"), ("red-invalid", "red, invalid (F$\\to$F)")):
    parts = [lab, f"{len(oof[(oof.cell == c) & (oof.method == 'B1_passfail') & (oof.repeat == 0)])}"]
    for m in methods_cell:
        g = oof[(oof.method == m) & (oof.cell == c)]
        pred = (g.p_valid >= 0.5).astype(float) if m == "A4_noCalib" else g.yhat
        acc_v = float((pred == 1).mean())
        abst = float(pred.isna().mean())
        cellstats.append({"cell": c, "method": m, "decided_valid": acc_v, "abstained": abst,
                          "decided_invalid": 1 - acc_v - abst})
        parts.append(f"{acc_v:.2f} / {abst:.2f}")
    rows.append(" & ".join(parts) + r" \\")
(TAB / "cell_table.tex").write_text("\n".join(rows))
pd.DataFrame(cellstats).to_csv(TAB / "per_cell_decisions.csv", index=False)
