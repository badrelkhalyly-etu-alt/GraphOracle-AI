#!/usr/bin/env python3
"""EXP-C2-01 — Development cycle 2: cost-aware selective decision rule (adaptive reduction of human review).
DEVELOPMENT DATA ONLY (out-of-fold predictions of EXP-C1-02).

Root cause (EXP-C1-01): the risk-target rule (joint risk <= 0.10) never rejects and reviews ~50 % of oracles whatever
the costs of errors and review. If review costs are stated, the decision should minimise J directly.
Rules compared for each verifier arm and cost profile (c_FA, c_FR; c_HR = 1):
  RISK   class-specific thresholds for joint risk <= 0.10 (current rule; recomputed on the other folds)
  BAYES  plug-in Bayes action on the calibrated p: argmin{(1-p) c_FA, p c_FR, c_HR}
  JOPT   class-specific thresholds minimising J on the out-of-fold predictions of the OTHER folds (cross-fitted)
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "campaign/results/EXP-C2-01"; OUT.mkdir(parents=True, exist_ok=True)
P = pd.read_csv(ROOT / "campaign/results/EXP-C1-02/predictions.csv.gz")
COSTS = {"balanced (5,5)": (5, 5), "review-cheap (10,3)": (10, 3), "acceptance-critical (20,2)": (20, 2),
         "review-expensive (2,1)": (2, 1)}
GRID_V = np.round(np.arange(0.50, 1.001, 0.01), 2); GRID_I = np.round(np.arange(0.50, 1.021, 0.02), 2)


def act(p, tv, ti):
    return np.where(p >= tv, 1.0, np.where(1 - p >= ti, 0.0, np.nan))


def J(h, y, cfa, cfr):
    return (cfa * np.sum((h == 1) & (y == 0)) + cfr * np.sum((h == 0) & (y == 1)) + np.sum(np.isnan(h))) / len(y)


def risk_rule(p, y, target=0.10):
    best = (0, 1.01, 1.01)
    for tv in GRID_V:
        for ti in GRID_I:
            h = act(p, tv, ti)
            if (np.sum((h == 1) & (y == 0)) + np.sum((h == 0) & (y == 1))) / len(y) <= target:
                c = np.mean(~np.isnan(h))
                if c > best[0]:
                    best = (c, tv, ti)
    return best[1:]


def jopt_rule(p, y, cfa, cfr):
    best = (np.inf, 1.01, 1.01)
    for tv in GRID_V:
        for ti in GRID_I:
            j = J(act(p, tv, ti), y, cfa, cfr)
            if j < best[0] - 1e-12:
                best = (j, tv, ti)
    return best[1:]


rows = []
for (arm, r), g in P.groupby(["arm", "repeat"]):
    for cname, (cfa, cfr) in COSTS.items():
        H = {k: np.full(len(g), np.nan) for k in ("RISK", "BAYES", "JOPT")}
        for k in sorted(g.fold.unique()):
            te = (g.fold == k).values; tr = ~te
            p_tr, y_tr, p_te = g.p_valid.values[tr], g.y.values[tr], g.p_valid.values[te]
            H["RISK"][te] = act(p_te, *risk_rule(p_tr, y_tr))
            H["JOPT"][te] = act(p_te, *jopt_rule(p_tr, y_tr, cfa, cfr))
            ea, er = (1 - p_te) * cfa, p_te * cfr
            H["BAYES"][te] = np.where((ea <= er) & (ea <= 1), 1.0, np.where((er < ea) & (er <= 1), 0.0, np.nan))
        y = g.y.values; red = (g.exec_buggy != "P").values
        for rule, h in H.items():
            rows.append({"arm": arm, "repeat": r, "costs": cname, "rule": rule, "J": J(h, y, cfa, cfr),
                         "HRR": float(np.mean(np.isnan(h))), "FA": int(np.sum((h == 1) & (y == 0))),
                         "FR": int(np.sum((h == 0) & (y == 1))),
                         "bugrev_kept": float(np.sum(red & (y == 1) & (h != 0)) / max(1, np.sum(red & (y == 1))))})
R = pd.DataFrame(rows); R.to_csv(OUT / "per_repeat.csv", index=False)
S = R.groupby(["arm", "costs", "rule"]).mean(numeric_only=True).drop(columns="repeat").round(3)
S.to_csv(OUT / "summary.csv"); print(S.to_string())
