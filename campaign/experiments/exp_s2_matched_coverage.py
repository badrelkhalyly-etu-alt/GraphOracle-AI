#!/usr/bin/env python3
"""EXP-S2-03 — Primary endpoint (DECISIONS D3): FAR at matched decision coverage c = 0.40 on GO-D4J (development).

For each method and test fold, the c-fraction of test oracles with the highest confidence max(p, 1-p) is decided;
the threshold uses only the test *scores*, never test labels (coverage matching is label-free).
FAR = accepted invalid / all invalid oracles (denominator reported). Selective risk = wrong / decided.
Uncertainty: cluster bootstrap over bug components (repeat 0) and spread over the 3 repeats.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
C = 0.40
go = pd.read_csv(ROOT / "campaign/results/EXP-S1/predictions_go_d4j.csv.gz")
go = go[go.rule == "fixed"]  # p_valid does not depend on the rule
A = pd.read_csv(ROOT / "results/consolidation/oof_consolidation.csv.gz")
A = A[(A.calib == "platt") & (A.rule == "point") & (A.view.isin(["A1_noCFG"]))].rename(columns={"view": "method"})
A["fold"] = -1
go = pd.concat([go, A[go.columns.intersection(A.columns)]], ignore_index=True)
OUT = ROOT / "campaign/results/EXP-S2-03"


def matched(g, c=C):
    """Decide the top-c most confident oracles of each test fold (folds identified by the fold column, or by the
    frozen partition when fold = -1, in which case components are re-mapped through EXP-S1 fold ids)."""
    conf = np.maximum(g.p_valid.values, 1 - g.p_valid.values)
    k = int(round(c * len(g)))
    order = np.argsort(-conf, kind="stable")
    dec = np.zeros(len(g), bool)
    dec[order[:k]] = True
    return dec


fold_of = go[go.method == "B7_full"].drop_duplicates(["repeat", "instance_id"]).set_index(["repeat", "instance_id"]).fold
go["fold"] = [fold_of.get((r, i), -1) for r, i in zip(go.repeat, go.instance_id)]
rows, per_inst = [], []
for (m, r, f), g in go.groupby(["method", "repeat", "fold"]):
    g = g.copy()
    g["decided"] = matched(g)
    per_inst.append(g)
P = pd.concat(per_inst)
P["acc_invalid"] = P.decided & (P.p_valid >= 0.5) & (P.y == 0)
P["wrong"] = P.decided & ((P.p_valid >= 0.5).astype(int) != P.y)
res = []
for (m, r), g in P.groupby(["method", "repeat"]):
    ninv = int((g.y == 0).sum())
    res.append({"method": m, "repeat": r, "n": len(g), "n_invalid": ninv, "coverage": g.decided.mean(),
                "accepted_invalid": int(g.acc_invalid.sum()), "FAR": g.acc_invalid.sum() / ninv,
                "selective_risk": g.wrong.sum() / g.decided.sum(),
                "FRR": int((g.decided & (g.p_valid < 0.5) & (g.y == 1)).sum()) / int((g.y == 1).sum())})
R = pd.DataFrame(res)
S = R.groupby("method").agg(n=("n", "first"), n_invalid=("n_invalid", "first"), coverage=("coverage", "mean"),
                           FAR=("FAR", "mean"), FAR_sd=("FAR", "std"), sel_risk=("selective_risk", "mean"),
                           sel_risk_sd=("selective_risk", "std"), FRR=("FRR", "mean"))
# cluster bootstrap CI (repeat 0) and paired difference vs B7_full
rng = np.random.default_rng(20261221)
r0 = P[P.repeat == 0]
base = r0[r0.method == "B7_full"].set_index("instance_id")
cis = []
for m, g in r0.groupby("method"):
    g = g.set_index("instance_id")
    b = base.loc[g.index]
    comps = g.component.values
    uc = np.unique(comps)
    idx = {c_: np.where(comps == c_)[0] for c_ in uc}
    far, dfar, risk = [], [], []
    yv = g.y.values
    for _ in range(2000):
        sel = np.concatenate([idx[c_] for c_ in rng.choice(uc, len(uc))])
        ni = max(1, (yv[sel] == 0).sum())
        fa = g.acc_invalid.values[sel].sum() / ni
        far.append(fa)
        dfar.append(fa - b.acc_invalid.values[sel].sum() / ni)
        risk.append(g.wrong.values[sel].sum() / max(1, g.decided.values[sel].sum()))
    far, dfar, risk = map(np.array, (far, dfar, risk))
    cis.append({"method": m, "FAR_r0": g.acc_invalid.sum() / (g.y == 0).sum(), "FAR_lo": np.percentile(far, 2.5),
                "FAR_hi": np.percentile(far, 97.5), "risk_lo": np.percentile(risk, 2.5),
                "risk_hi": np.percentile(risk, 97.5), "dFAR_vs_B7": dfar.mean(),
                "dFAR_lo": np.percentile(dfar, 2.5), "dFAR_hi": np.percentile(dfar, 97.5),
                "dFAR_p": min(1.0, 2 * min(np.mean(dfar >= 0), np.mean(dfar <= 0)))})
T = S.join(pd.DataFrame(cis).set_index("method"))
T.to_csv(OUT / "far_at_coverage040.csv")
pd.set_option("display.width", 250)
print(T.round(3).to_string())
