#!/usr/bin/env python3
"""Tables, figures and LaTeX macros for the consolidation study (P1-P4) and the
retrospective quality-cost analysis. Everything is computed from stored predictions."""
import json
import re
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

C = ROOT / "results/consolidation"
FIG, PAP = C / "figures", ROOT / "paper"
FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.bbox": "tight"})
LAB = {"A1_noCFG": "no CFG", "B7_full": "global CFG", "G3_slice": "assertion slice",
       "G4_sliceDeps": "slice + dependences", "G5_globalSlice": "global + slice + dep.",
       "B1_passfail": "B1 pass/fail", "B2_coverage": "B2 coverage", "B4_rules": "B4 rules"}
macros = []


_DIG = {"0": "Zero", "1": "One", "2": "Two", "3": "Three", "4": "Four", "5": "Five", "6": "Six", "7": "Seven",
        "8": "Eight", "9": "Nine"}


def mac(name, v, fmt="{:.3f}"):
    name = re.sub(r"[^A-Za-z]", "", "".join(_DIG.get(ch, ch) for ch in name.replace("_", " ").title().replace(" ", "")))
    macros.append(f"\\newcommand{{\\{name}}}{{{fmt.format(v) if isinstance(v, (float, np.floating)) else v}}}")


def f3(v, s=None):
    if pd.isna(v):
        return "--"
    return f"{v:.3f}" if s is None or pd.isna(s) or s < 5e-4 else f"{v:.3f}$\\pm${s:.3f}"


study = pd.read_csv(C / "cfg_and_calibration_study.csv")
# ---------------- Table: CFG study (Platt, point rule = frozen main protocol)
rows = []
for v in ["A1_noCFG", "B7_full", "G3_slice", "G4_sliceDeps", "G5_globalSlice"]:
    r = study[(study.view == v) & (study.calib == "platt") & (study.rule == "point")].iloc[0]
    rows.append(" & ".join([LAB[v], f3(r.full_cov_accuracy, r.full_cov_accuracy_sd), f3(r.aurc, r.aurc_sd),
                            f3(r.risk_at_cov80, r.risk_at_cov80_sd), f3(r.decision_coverage), f3(r.selective_risk),
                            f3(r.false_acceptance_rate), f3(r.false_rejection_rate)]) + r" \\")
    for col in ("full_cov_accuracy", "aurc", "risk_at_cov80", "decision_coverage", "selective_risk",
                "false_acceptance_rate", "false_rejection_rate", "brier", "ece"):
        mac(f"cfg{v}{col}", r[col])
(PAP / "cfg_study_table.tex").write_text("\n".join(rows))

# ---------------- Table: calibration study for B7 and G4
rows = []
for v in ["B7_full", "G4_sliceDeps"]:
    for cal in ["none", "platt", "temperature", "isotonic"]:
        for rule in ["point", "bound"]:
            r = study[(study.view == v) & (study.calib == cal) & (study.rule == rule)].iloc[0]
            rows.append(" & ".join([LAB[v] if (cal == "none" and rule == "point") else "", cal, rule,
                                    f3(r.decision_coverage), f3(r.selective_risk), f3(r.false_acceptance_rate),
                                    f3(r.false_rejection_rate), f3(r.human_review_rate), f3(r.aurc), f3(r.brier),
                                    f3(r.ece), f3(r.max_cov_at_risk10_posthoc)]) + r" \\")
            for col in ("decision_coverage", "selective_risk", "false_acceptance_rate", "false_rejection_rate",
                        "brier", "ece", "aurc", "max_cov_at_risk10_posthoc", "human_review_rate"):
                mac(f"cal{v}{cal}{rule}{col}", r[col])
        rows.append(r"\midrule")
(PAP / "calibration_table.tex").write_text("\n".join(rows[:-1]))

# ---------------- LLM corpus
llm = pd.read_csv(C / "llm_corpus_eval.csv")
lp = pd.read_csv(C / "llm_predictions.csv.gz")
rows = []
order = [("B1_passfail", "-", "-"), ("B2_coverage", "-", "-"), ("B4_rules", "-", "-")] + \
        [(v, "platt", "point") for v in ["A1_noCFG", "B7_full", "G3_slice", "G4_sliceDeps", "G5_globalSlice"]]
for m, cal, rule in order:
    r = llm[(llm.method == m) & (llm.calib == cal) & (llm.rule == rule)].iloc[0]
    g = lp[(lp.method == m) & (lp.calib == cal) & (lp.rule == rule)]
    red = g[g.exec_buggy != "P"]
    red_valid_dec = float((red[red.y == 1].yhat == 1).mean()) if (red.y == 1).any() else np.nan
    red_valid_rev = float(red[red.y == 1].yhat.isna().mean()) if (red.y == 1).any() else np.nan
    rows.append(" & ".join([LAB[m], f3(r.decision_coverage), f3(r.selective_risk), f3(r.false_rejection_rate),
                            f3(r.full_cov_accuracy) if "full_cov_accuracy" in r else "--",
                            f"{red_valid_dec:.2f} / {red_valid_rev:.2f}"]) + r" \\")
    for col in ("decision_coverage", "selective_risk", "false_rejection_rate", "full_cov_accuracy"):
        if col in r and not pd.isna(r[col]):
            mac(f"llm{m}{col}", r[col])
    mac(f"llm{m}redvalidaccepted", red_valid_dec, "{:.2f}")
    mac(f"llm{m}redvalidreview", red_valid_rev, "{:.2f}")
(PAP / "llm_table.tex").write_text("\n".join(rows))
cells = {}
for f in sorted((ROOT / "datasets/processed/llm_lang").glob("*.json")):
    d = json.loads(f.read_text())
    for i in d["instances"]:
        cells[i["label_cell"]] = cells.get(i["label_cell"], 0) + 1
n_llm = sum(cells.values())
mac("llmN", n_llm, "{}")
for k, v in cells.items():
    mac("llmCell" + k, v, "{}")
man = json.loads((ROOT / "experiments/llm_corpus/generated/manifest.json").read_text())
mac("llmClasses", len(man["tests"]), "{}")
nasserts = sum(json.loads(f.read_text()).get("n_assertions", 0) for f in (ROOT / "datasets/processed/llm_lang").glob("*.json"))
mac("llmAssertions", nasserts, "{}")
probe = json.loads((C / "artifact_probe.json").read_text())
mac("probeAll", probe["all"]["auc_origin"])
mac("probePass", probe["passing_on_buggy"]["auc_origin"])
mac("probeFail", probe["failing_on_buggy"]["auc_origin"])

# ---------------- Molinelli audit
aud = json.loads((C / "molinelli_audit.json").read_text())["checks"]
for k, v in aud.items():
    mac("aud" + k, v, "{}")

# ---------------- Figure: CFG study (AURC and full-coverage accuracy)
fig, axs = plt.subplots(1, 2, figsize=(7.0, 1.9))
vs = ["A1_noCFG", "B7_full", "G3_slice", "G4_sliceDeps", "G5_globalSlice"]
sub = study[(study.calib == "platt") & (study.rule == "point")].set_index("view").loc[vs]
axs[0].bar(range(5), sub.aurc, yerr=sub.aurc_sd, color=["#8a93a1", "#1b2330", "#24527a", "#1f7a63", "#a77b12"], capsize=2)
axs[0].set_ylabel("AURC (GO-D4J, lower is better)")
axs[1].bar(range(5), sub.full_cov_accuracy, yerr=sub.full_cov_accuracy_sd,
           color=["#8a93a1", "#1b2330", "#24527a", "#1f7a63", "#a77b12"], capsize=2)
axs[1].set_ylabel("accuracy at full coverage")
axs[1].set_ylim(0.7, 0.82)
for ax in axs:
    ax.set_xticks(range(5), [LAB[v] for v in vs], rotation=20, ha="right", fontsize=6.5)
fig.savefig(FIG / "cfg_study.pdf")

# ---------------- Figure: calibration study (B7) risk vs coverage per calibrator/rule
fig, ax = plt.subplots(figsize=(3.4, 2.3))
mk = {"point": "o", "bound": "^"}
col = {"none": "#8a93a1", "platt": "#1b2330", "temperature": "#24527a", "isotonic": "#1f7a63"}
for _, r in study[study.view == "B7_full"].iterrows():
    ax.scatter(r.decision_coverage, r.selective_risk, marker=mk[r.rule], color=col[r.calib], s=28)
ax.axhline(0.10, ls="--", color="#b4432f", lw=0.8)
ax.text(0.231, 0.102, "target risk 0.10", fontsize=6, color="#b4432f")
for c_, cc in col.items():
    ax.scatter([], [], color=cc, label=c_)
for r_, m_ in mk.items():
    ax.scatter([], [], marker=m_, color="k", label=f"rule: {r_}")
ax.legend(fontsize=5.5, frameon=False, ncol=2)
ax.set_xlabel("decision coverage (test folds)")
ax.set_ylabel("selective risk (test folds)")
fig.savefig(FIG / "calibration_study.pdf")

# ---------------- Retrospective quality-cost analysis
main = pd.read_csv(ROOT / "results/raw/oof_predictions.csv.gz")
cons = pd.read_csv(C / "oof_consolidation.csv.gz")
cons = cons[(cons.calib == "platt") & (cons.rule == "point") & (cons.view == "G4_sliceDeps")].rename(columns={"view": "method"})


def rates(g):
    n = len(g)
    fa = ((g.yhat == 1) & (g.y == 0)).sum() / n
    fr = ((g.yhat == 0) & (g.y == 1)).sum() / n
    hr = g.yhat.isna().sum() / n
    return fa, fr, hr


R = {}
for m in ["B1_passfail", "A4_noCalib", "B7_full", "A1_noCFG"]:
    R[m] = np.mean([rates(g) for _, g in main[main.method == m].groupby("repeat")], axis=0)
R["G4_sliceDeps"] = np.mean([rates(g) for _, g in cons.groupby("repeat")], axis=0)
scen = {"S1 (cFA=10,cFR=2,cHR=1)": (10, 2, 1), "S2 (cFA=5,cFR=5,cHR=1)": (5, 5, 1), "S3 (cFA=2,cFR=1,cHR=1)": (2, 1, 1)}
rows = []
LBL = {"B1_passfail": "B1 pass/fail", "A4_noCalib": "verifier, no abstention", "B7_full": "verifier (B7), abstention",
       "A1_noCFG": "verifier w/o CFG, abstention", "G4_sliceDeps": "slice+dep., abstention"}
for m, (fa, fr, hr) in R.items():
    js = [cfa * fa + cfr * fr + chr_ * hr for (cfa, cfr, chr_) in scen.values()]
    rows.append(" & ".join([LBL[m], f"{fa:.3f}", f"{fr:.3f}", f"{hr:.3f}"] + [f"{j:.3f}" for j in js]) + r" \\")
    for k, j in zip(("one", "two", "three"), js):
        mac(f"cost{m}{k}", j)
    mac(f"rate{m}fa", fa)
    mac(f"rate{m}fr", fr)
    mac(f"rate{m}hr", hr)
(PAP / "cost_table.tex").write_text("\n".join(rows))
# sensitivity: J as a function of cFA/cHR with cFR = cHR = 1
ratios = np.linspace(1, 20, 60)
fig, ax = plt.subplots(figsize=(3.4, 2.2))
for m, (fa, fr, hr) in R.items():
    ax.plot(ratios, ratios * fa + fr + hr, label=LBL[m], lw=1.6 if m == "B7_full" else 1.0)
ax.set_xlabel(r"$c_{FA}/c_{HR}$  (with $c_{FR}=c_{HR}=1$)")
ax.set_ylabel(r"expected cost $J$ per oracle")
ax.legend(fontsize=5.5, frameon=False)
fig.savefig(FIG / "cost_sensitivity.pdf")
# break-even ratio B7 vs B1
fa1, fr1, hr1 = R["B1_passfail"]
fa7, fr7, hr7 = R["B7_full"]
be = ((fr7 + hr7) - (fr1 + hr1)) / (fa1 - fa7) if fa1 > fa7 else float("nan")
mac("costBreakEvenBsevenBone", be, "{:.1f}")

# ---------------- Confusion matrices figure (main study, mean counts)
summ = pd.read_csv(ROOT / "results/tables/summary_mean.csv").set_index("method")
fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.0))
for ax, m in zip(axs, ["B1_passfail", "A4_noCalib", "B7_full"]):
    r = summ.loc[m]
    M = np.array([[r.cm_VV, r.cm_VI, r.cm_V_abstain], [r.cm_IV, r.cm_II, r.cm_I_abstain]])
    ax.imshow(M, cmap="Greys", vmin=0, vmax=M.max() * 1.6)
    for a in range(2):
        for b in range(3):
            ax.text(b, a, f"{M[a, b]:.0f}", ha="center", va="center", fontsize=8,
                    color="#1f7a63" if (a == b) else ("#b4432f" if b < 2 else "#a77b12"))
    ax.set_xticks([0, 1, 2], ["VALID", "INVALID", "UNKNOWN"], fontsize=6)
    ax.set_yticks([0, 1], ["valid", "invalid"], fontsize=6)
    ax.set_title(LBL.get(m, m), fontsize=7)
axs[0].set_ylabel("ground truth")
fig.savefig(FIG / "confusion.pdf")

(PAP / "consolidation_macros.tex").write_text("% AUTO-GENERATED by experiments/consolidation_report.py\n" + "\n".join(macros) + "\n")
for f in FIG.glob("*.pdf"):
    (PAP / "figures").mkdir(exist_ok=True)
    (PAP / "figures" / f.name).write_bytes(f.read_bytes())
print(len(macros), "macros; break-even", be)
