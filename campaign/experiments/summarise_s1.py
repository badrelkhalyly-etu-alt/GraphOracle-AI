#!/usr/bin/env python3
"""Summaries for EXP-S1-01/02: extended metrics, hypothetical-cost evaluation, paired cluster bootstrap."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "decision-engine")]
from goengine import metrics as MT  # noqa: E402

D = ROOT / "campaign/results/EXP-S1"
cfg = json.load(open(D / "config.json"))
SC = cfg["scenarios"]


def cost(y, yh, s):
    cfa, cfr, chr_ = SC[s]
    acc, rej, rev = yh == 1, yh == 0, np.isnan(yh)
    return np.where(acc & (y == 0), cfa, 0) + np.where(rej & (y == 1), cfr, 0) + np.where(rev, chr_, 0)


def mcc(y, h):
    tp = np.sum((h == 1) & (y == 1)); tn = np.sum((h == 0) & (y == 0))
    fp = np.sum((h == 1) & (y == 0)); fn = np.sum((h == 0) & (y == 1))
    d = np.sqrt(float((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn)))
    return float((tp * tn - fp * fn) / d) if d else 0.0


def block(g):
    y, yh, p = g.y.values, g.yhat.values.astype(float), g.p_valid.values
    m = MT.selective_metrics(y, yh)
    conf = m.pop("confusion")
    d = ~np.isnan(yh)
    hd, yd = yh[d], y[d]
    for cls, nm in ((1, "valid"), (0, "invalid")):
        tp = np.sum((hd == cls) & (yd == cls))
        m[f"prec_{nm}"] = tp / max(1, np.sum(hd == cls))
        m[f"rec_{nm}_decided"] = tp / max(1, np.sum(yd == cls))
    h = (p >= 0.5).astype(int)
    m["full_cov_accuracy"] = float(np.mean(h == y))
    m["full_cov_balanced_acc"] = 0.5 * (np.mean(h[y == 1] == 1) + np.mean(h[y == 0] == 0)) if (y == 0).any() else np.nan
    m["full_cov_mcc"] = mcc(y, h)
    m.update(aurc=MT.aurc(y, p), brier=MT.brier(y, p), ece=MT.ece(y, p))
    m.update(MT.bug_detection(g.bug.values, g.exec_buggy.values, y, yh))
    for s in SC:
        m[f"cost_{s}"] = float(cost(y, yh, s).mean())
    m["n"] = len(y)
    m["n_invalid"] = int((y == 0).sum())
    return m


def summarise(df):
    out = []
    for (meth, rule), g in df.groupby(["method", "rule"]):
        per = pd.DataFrame([block(gr) for _, gr in g.groupby("repeat")])
        row = {"method": meth, "rule": rule}
        for c in per.columns:
            row[c] = per[c].mean()
            row[c + "_sd"] = per[c].std()
        out.append(row)
    return pd.DataFrame(out)


go = pd.read_csv(D / "predictions_go_d4j.csv.gz")
tab = summarise(go)
# majority (always-VALID) and pass/fail references on the same instances (repeat 0 rows of one method)
ref = go[(go.method == "B7_full") & (go.rule == "fixed")]
maj = []
for r, g in ref.groupby("repeat"):
    y = g.y.values
    yh = np.ones(len(y))
    m = MT.selective_metrics(y, yh); m.pop("confusion")
    m.update(full_cov_accuracy=float(y.mean()), full_cov_balanced_acc=0.5, full_cov_mcc=0.0,
             **{f"cost_{s}": float(cost(y, yh, s).mean()) for s in SC})
    m.update(MT.bug_detection(g.bug.values, g.exec_buggy.values, y, yh))
    maj.append(m)
mj = pd.DataFrame(maj).mean().to_dict()
tab = pd.concat([tab, pd.DataFrame([{"method": "B1_majority_valid", "rule": "-", **mj}])], ignore_index=True)
tab.to_csv(D / "summary_go_d4j.csv", index=False)

llm = pd.read_csv(D / "predictions_llm.csv.gz")
tl = summarise(llm)
tl.to_csv(D / "summary_llm.csv", index=False)

# ---- paired cluster bootstrap (repeat 0, components as clusters): candidate - B7_full
rng = np.random.default_rng(20261221)
pairs = []
r0 = go[go.repeat == 0]
base = r0[(r0.method == "B7_full")]
for (meth, rule), g in r0.groupby(["method", "rule"]):
    if meth == "B7_full":
        continue
    b = base[base.rule == rule].set_index("instance_id").loc[g.instance_id]
    comps = g.component.values
    uc = np.unique(comps)
    idx = {c: np.where(comps == c)[0] for c in uc}
    yv = g.y.values
    ca = {s: cost(yv, g.yhat.values.astype(float), s) for s in SC}
    cb = {s: cost(yv, b.yhat.values.astype(float), s) for s in SC}
    pa, pb = g.p_valid.values, b.p_valid.values
    stats = {f"d_cost_{s}": [] for s in SC} | {"d_aurc": []}
    for _ in range(1000):
        sel = np.concatenate([idx[c] for c in rng.choice(uc, len(uc))])
        for s in SC:
            stats[f"d_cost_{s}"].append(ca[s][sel].mean() - cb[s][sel].mean())
        stats["d_aurc"].append(MT.aurc(yv[sel], pa[sel]) - MT.aurc(yv[sel], pb[sel]))
    row = {"method": meth, "rule": rule}
    for k_, v in stats.items():
        v = np.array(v)
        row[k_] = float(np.mean(v)); row[k_ + "_lo"] = float(np.percentile(v, 2.5))
        row[k_ + "_hi"] = float(np.percentile(v, 97.5))
        row[k_ + "_p"] = float(min(1.0, 2 * min(np.mean(v >= 0), np.mean(v <= 0))))
    pairs.append(row)
P = pd.DataFrame(pairs)
# Holm-Bonferroni within each statistic across all compared (method, rule) pairs
for k_ in [c for c in P.columns if c.endswith("_p")]:
    order = np.argsort(P[k_].values)
    m_ = len(order)
    adj = np.empty(m_)
    run = 0.0
    for rank, ix in enumerate(order):
        run = max(run, min(1.0, (m_ - rank) * P[k_].values[ix]))
        adj[ix] = run
    P[k_ + "_holm"] = adj
P.to_csv(D / "paired_vs_B7.csv", index=False)

# ---- frozen A1_noCFG (consolidation study, identical partitions) vs late fusion, repeat 0
A = pd.read_csv(ROOT / "results/consolidation/oof_consolidation.csv.gz")
A = A[(A.view == "A1_noCFG") & (A.calib == "platt") & (A.rule == "point") & (A.repeat == 0)].set_index("instance_id")
rows_a = []
for meth in ["F_simplex", "F_simplex_noGraph", "F_eq", "F_gate", "B7_full"]:
    g = r0[(r0.method == meth) & (r0.rule == "fixed")]
    if g.empty:
        continue
    a = A.loc[g.instance_id]
    comps = g.component.values
    uc = np.unique(comps)
    idx = {c: np.where(comps == c)[0] for c in uc}
    yv = g.y.values
    ds = []
    for _ in range(1000):
        sel = np.concatenate([idx[c] for c in rng.choice(uc, len(uc))])
        ds.append(MT.aurc(yv[sel], g.p_valid.values[sel]) - MT.aurc(yv[sel], a.p_valid.values[sel]))
    ds = np.array(ds)
    rows_a.append({"method": meth, "vs": "A1_noCFG(frozen)", "d_aurc": ds.mean(), "lo": np.percentile(ds, 2.5),
                   "hi": np.percentile(ds, 97.5), "p": min(1.0, 2 * min(np.mean(ds >= 0), np.mean(ds <= 0)))})
pd.DataFrame(rows_a).to_csv(D / "paired_vs_A1.csv", index=False)
print(pd.DataFrame(rows_a).round(3).to_string())

# fusion weights by execution outcome
w = pd.read_csv(D / "fusion_weights.csv.gz")
w.groupby(["kind", "exec_buggy"])[["w_sem", "w_graph", "w_exec"]].mean().round(3).to_csv(D / "fusion_weights_summary.csv")
pd.read_csv(D / "timing.csv").groupby("method").mean(numeric_only=True).to_csv(D / "timing_summary.csv")

show = ["method", "rule", "decision_coverage", "selective_risk", "false_acceptance_rate", "false_rejection_rate",
        "human_review_rate", "aurc", "brier", "ece", "full_cov_accuracy", "full_cov_mcc", "bug_detection_rate",
        "cost_S1", "cost_S2", "cost_S3"]
pd.set_option("display.width", 250)
print(tab[show].round(3).to_string())
