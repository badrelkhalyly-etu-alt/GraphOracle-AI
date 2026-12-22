#!/usr/bin/env python3
"""EXP-S4-01 — Cost-sensitive conditional advantage on the fresh confirmatory corpus (E5: CLI, CSV, Codec).

Uses only the write-once predictions of EXP-S3-05 (no model is refitted, nothing is tuned on E5).
Expected operational cost of a policy pi on a corpus:
    J(pi) = c_FA * FA(pi) + c_FR * FR(pi) + c_HR * HR(pi)        (counts; costs are HYPOTHETICAL)
For two policies, J(a) < J(b)  <=>  c_FA (FA_b - FA_a) + c_FR (FR_b - FR_a) > c_HR (HR_a - HR_b).
Outputs: policy counts, break-even boundaries, cost-regime map (cost-optimal policy per (c_FA, c_FR) with c_HR = 1),
probability-of-advantage maps from a bug-cluster bootstrap, Pareto frontier in (FA, FR, HR), review-budget curves,
and figures (results/publication_figures/cost_*.pdf).

Configurations (paper names): CV = concatenated verifier (original); LFV = late-fusion verifier;
SEV = semantic-evidence verifier. Policies:
    PF     pass/fail filtering (accept green, reject red)
    RR     retain every oracle and send it to human review
    PF+R   accept green, send red to review (never rejects)
    *-tau  frozen operating point (CV, LFV: confidence threshold; SEV: class-specific thresholds)
    *-b    review budget b: the b least-confident oracles go to review, the rest follow the model's verdict
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "campaign/experiments"), str(ROOT / "java-analyzer"), str(ROOT / "decision-engine")]
from fusionlib import decide  # noqa: E402

OUT = ROOT / "campaign/results/EXP-S4-01"
OUT.mkdir(parents=True, exist_ok=True)
D = pd.read_csv(ROOT / "campaign/results/EXP-S3-05/e5_predictions.csv.gz")
F3 = json.loads((ROOT / "campaign/models/FROZEN_S3.json").read_text())["candidate_S3"]
F2 = json.loads((ROOT / "campaign/models/FROZEN.json").read_text())["candidate_F_simplex"]
TAU_V1 = 0.821168784505357
y = D.y.values
red = D.exec_buggy.isin(["F", "E"]).values
bug = D.bug.values
N = len(y)
P = {"CV": D.p_v1_B7_full.values, "LFV": D.p_S2_F_simplex.values, "SEV": D.p_S3_candidate.values}


def budget_policy(p, b):
    """Review the b least-confident oracles; the others follow the verdict p >= 0.5."""
    conf = np.maximum(p, 1 - p)
    out = (p >= 0.5).astype(float)
    if b > 0:
        out[np.argsort(conf, kind="stable")[:b]] = np.nan
    return out


def counts(h, sel=None):
    s = np.arange(N) if sel is None else sel
    hh, yy, rr = h[s], y[s], red[s]
    rv = rr & (yy == 1)
    return {"FA": int(np.sum((hh == 1) & (yy == 0))), "FR": int(np.sum((hh == 0) & (yy == 1))),
            "HR": int(np.sum(np.isnan(hh))), "n": len(s), "n_invalid": int((yy == 0).sum()),
            "n_red_valid": int(rv.sum()), "auto_bug_detection": int(np.sum(rv & (hh == 1))),
            "bug_revealing_preserved": int(np.sum(rv & (hh != 0)))}


POL = {
    "PF": np.where(red, 0.0, 1.0),
    "RR": np.full(N, np.nan),
    "PF+R": np.where(red, np.nan, 1.0),
    "CV-tau": decide("fixed", P["CV"], TAU_V1),
    "LFV-tau": decide("fixed", P["LFV"], F2["tau_fixed"]),
    "SEV-tau": decide("classwise", P["SEV"], (F3["tau_V"], F3["tau_I"])),
}
B_MATCH = int(np.isnan(POL["SEV-tau"]).sum())  # review budget of the SEV operating point (148 on E5)
for m in P:
    POL[f"{m}-b{B_MATCH}"] = budget_policy(P[m], B_MATCH)
rows = [{"policy": k, **counts(v)} for k, v in POL.items()]
T = pd.DataFrame(rows)
T.to_csv(OUT / "policy_counts.csv", index=False)

# ---- break-even boundaries between selected pairs (linear in costs; c_HR normalised to 1)
pairs = [("SEV-tau", "PF"), ("CV-tau", "PF"), ("LFV-tau", "PF"), ("SEV-tau", "RR"), ("SEV-tau", "PF+R"),
         ("SEV-tau", "CV-tau"), (f"SEV-b{B_MATCH}", f"CV-b{B_MATCH}"), (f"CV-b{B_MATCH}", "PF+R")]
be = []
cnt = T.set_index("policy")
for a, b in pairs:
    dFA, dFR, dHR = (cnt.loc[b, "FA"] - cnt.loc[a, "FA"], cnt.loc[b, "FR"] - cnt.loc[a, "FR"],
                     cnt.loc[a, "HR"] - cnt.loc[b, "HR"])
    be.append({"a": a, "b": b, "condition_a_cheaper": f"{dFA}*c_FA + {dFR}*c_FR > {dHR}*c_HR",
               "dFA": int(dFA), "dFR": int(dFR), "dHR": int(dHR)})
BE = pd.DataFrame(be)
BE.to_csv(OUT / "break_even.csv", index=False)

# ---- cost grid (c_HR = 1), regime map and bootstrap probability of advantage
g = np.logspace(-1, 2, 61)
CFA, CFR = np.meshgrid(g, g, indexing="ij")
names = ["PF", "RR", "PF+R", "CV-tau", "LFV-tau", "SEV-tau"]
J = np.stack([CFA * cnt.loc[k, "FA"] + CFR * cnt.loc[k, "FR"] + cnt.loc[k, "HR"] for k in names])
regime = J.argmin(0)
np.save(OUT / "regime_map.npy", regime)
rng = np.random.default_rng(20261221)
ub = np.unique(bug)
idx = {b_: np.where(bug == b_)[0] for b_ in ub}
NB = 1000
boots = [np.concatenate([idx[b_] for b_ in rng.choice(ub, len(ub))]) for _ in range(NB)]


def boot_counts(name):
    h = POL[name]
    return np.array([[np.sum((h[s] == 1) & (y[s] == 0)), np.sum((h[s] == 0) & (y[s] == 1)), np.sum(np.isnan(h[s]))]
                     for s in boots], float)


BC = {k: boot_counts(k) for k in POL}
prob = {}
for a, b in [("SEV-tau", "PF"), ("CV-tau", "PF"), ("SEV-tau", "CV-tau"), (f"SEV-b{B_MATCH}", f"CV-b{B_MATCH}")]:
    d = BC[a] - BC[b]  # (NB, 3)
    dJ = CFA[None] * d[:, 0, None, None] + CFR[None] * d[:, 1, None, None] + d[:, 2, None, None]
    prob[(a, b)] = (dJ < 0).mean(0)
    np.save(OUT / f"prob_advantage_{a}_vs_{b}.npy".replace("+", "p"), prob[(a, b)])
# CIs of the cost difference at named illustrative points
pts = {"review-cheap (c_FA=10, c_FR=3)": (10, 3), "balanced (c_FA=5, c_FR=5)": (5, 5),
       "acceptance-critical (c_FA=20, c_FR=2)": (20, 2), "review-expensive (c_FA=2, c_FR=1)": (2, 1)}
ci = []
for (a, b) in [("SEV-tau", "PF"), ("CV-tau", "PF"), ("SEV-tau", "CV-tau"), ("SEV-tau", "RR"),
               (f"SEV-b{B_MATCH}", f"CV-b{B_MATCH}"), (f"CV-b{B_MATCH}", "PF+R"), (f"SEV-b{B_MATCH}", "PF+R")]:
    d = BC[a] - BC[b]
    for lab, (cfa, cfr) in pts.items():
        dj = (cfa * d[:, 0] + cfr * d[:, 1] + d[:, 2]) / N
        ci.append({"a": a, "b": b, "costs (c_HR=1)": lab, "dJ_per_oracle": dj.mean(),
                   "lo": np.percentile(dj, 2.5), "hi": np.percentile(dj, 97.5), "P(a cheaper)": (dj < 0).mean()})
CI = pd.DataFrame(ci)
CI.to_csv(OUT / "cost_difference_ci.csv", index=False)

# ---- Pareto frontier in (FA, FR, HR) over fixed policies and budget sweeps
sweep = []
for m in P:
    for b in range(0, N + 1, 2):
        c = counts(budget_policy(P[m], b))
        sweep.append({"config": m, "budget": b, **c})
for b in range(0, N + 1, 2):
    # PF+R with budget b: review red oracles first (in order of confidence of none: all red), then accept/reject
    h = np.where(red, 0.0, 1.0)
    order = np.r_[np.where(red)[0], np.where(~red)[0]]
    h[order[:b]] = np.nan
    sweep.append({"config": "PF+review", "budget": b, **counts(h)})
S = pd.DataFrame(sweep)
S.to_csv(OUT / "budget_sweep.csv", index=False)
fixed = T[["policy", "FA", "FR", "HR"]].rename(columns={"policy": "config"})
allp = pd.concat([fixed.assign(kind="operating point"),
                  S[["config", "budget", "FA", "FR", "HR"]].assign(kind="budget sweep")], ignore_index=True)
V = allp[["FA", "FR", "HR"]].values
dominated = np.array([np.any(np.all(V <= v, 1) & np.any(V < v, 1)) for v in V])
allp["pareto"] = ~dominated
allp.to_csv(OUT / "pareto_points.csv", index=False)
json.dump({"review_budget_matched": B_MATCH, "N": N, "n_invalid": int((y == 0).sum()), "n_red_valid": int((red & (y == 1)).sum()),
           "cost_note": "all cost coefficients are hypothetical; c_HR normalised to 1",
           "pareto_operating_points": allp[(allp.kind == "operating point") & allp.pareto].config.tolist()},
          open(OUT / "summary.json", "w"), indent=1)
pd.set_option("display.width", 220)
print(T.to_string())
print(BE.to_string())
print(CI.round(3).to_string())
print("Pareto operating points:", allp[(allp.kind == "operating point") & allp.pareto].config.tolist())
