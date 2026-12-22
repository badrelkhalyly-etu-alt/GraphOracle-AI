#!/usr/bin/env python3
"""Comparative benchmark on a confirmatory population with the pre-registered endpoints and superiority margins.

  python campaign/experiments/exp_confirmatory_benchmark.py --population e7   # unseen projects (primary confirmatory)
  python campaign/experiments/exp_confirmatory_benchmark.py --population e5   # CLI/CSV/Codec (already opened: the
                                                                             # RAC-augmented verifier is exploratory here)
Input: a write-once prediction table (frozen GraphOracle-AI configurations, deterministic baselines) plus competitor
prediction files results/advanced_comparisons/<tag>/<population>_predictions.csv (valid RUN_INFO required).
Output: campaign/results/BENCH-<population>/ metrics, paired bootstrap with Holm, superiority matrix.
Superiority of A over B on an endpoint: 95 % bug-cluster CI excludes 0 in A's favour, Holm p < 0.05 within the
pair's endpoint family, and |effect| >= margin (FAR 0.02, FRR 0.02, HRR 0.05, J 0.10 per oracle; AURC 0.01, MCC 0.05).
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "campaign/experiments"), str(ROOT / "java-analyzer"), str(ROOT / "decision-engine")]
from fusionlib import decide, RACSEVFusionModel  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--population", choices=["e5", "e7"], required=True)
ap.add_argument("--bootstrap", type=int, default=2000)
a = ap.parse_args()
POP = a.population
OUT = ROOT / f"campaign/results/BENCH-{POP}"; OUT.mkdir(parents=True, exist_ok=True)
RNG = np.random.default_rng(20261221)
F3 = json.loads((ROOT / "campaign/models/FROZEN_S3.json").read_text())["candidate_S3"]
F2 = json.loads((ROOT / "campaign/models/FROZEN.json").read_text())["candidate_F_simplex"]
FC = json.loads((ROOT / "campaign/models/FROZEN_CYCLES.json").read_text())["candidate_RAC_SEV"]
TAU_V1 = 0.821168784505357
SRC = {"e7": ROOT / "campaign/results/EXP-E7-00/e7_predictions.csv.gz",
       "e5": ROOT / "campaign/results/EXP-E5-RAC/e5_predictions_with_rac.csv.gz"}[POP]
D = pd.read_csv(SRC)
y = D.y.values; red = D.exec_buggy.isin(["F", "E"]).values; bug = D.bug.values; N = len(y)
P = {"CV": D.p_v1_B7_full.values, "LFV": D.p_S2_F_simplex.values, "SEV": D.p_S3_candidate.values, "RAC-SEV": D.p_RAC_SEV.values}
H = {"PF": np.where(red, 0.0, 1.0), "PF+R": np.where(red, np.nan, 1.0), "RR": np.full(N, np.nan),
     "COV": D.d_COV.values.astype(float),
     "CV": decide("fixed", P["CV"], TAU_V1), "LFV": decide("fixed", P["LFV"], F2["tau_fixed"]),
     "SEV": decide("classwise", P["SEV"], (F3["tau_V"], F3["tau_I"])),
     "RAC-SEV": decide("classwise", P["RAC-SEV"], (FC["tau_V"], FC["tau_I"])),
     "RAC-SEV-Bayes(5,5)": RACSEVFusionModel.bayes_decision(P["RAC-SEV"], 5, 5),
     "SEV-Bayes(5,5)": RACSEVFusionModel.bayes_decision(P["SEV"], 5, 5)}
P["RAC-SEV-Bayes(5,5)"], P["SEV-Bayes(5,5)"] = P["RAC-SEV"], P["SEV"]
if "d_MUT" in D and D.mutation_score.notna().any():
    H["MUT"] = D.d_MUT.values.astype(float)
STATUS = {k: "frozen, scored once" for k in H}
for tag in ("B5_encoder_frozen_head", "B5_encoder_finetuned", "B6_nli", "B7_judge_qwen", "B7_judge_deepseek",
            "B7_judge_granite", "B7_judge_qwen_small_cpu"):
    f = ROOT / "results/advanced_comparisons" / tag / f"{POP}_predictions.csv"
    ri = f.parent / "RUN_INFO.json"
    if not (f.exists() and ri.exists()):
        STATUS[tag] = "not executed for this population"; continue
    info = json.loads(ri.read_text())
    if info.get("backend") != "hf" or info.get("limited_debug_run"):
        STATUS[tag] = "refused (mock or debug run)"; continue
    C = pd.read_csv(f).set_index("instance_id").reindex(D.instance_id)
    P[tag] = C.p_valid.values.astype(float)
    H[tag] = C.decision.map({"ACCEPT": 1.0, "REJECT": 0.0}).astype(float).values
    STATUS[tag] = f"executed ({info.get('model_id', tag)})"
B_REVIEW = int(np.isnan(H["SEV"]).sum())


def ece(p, yy, k=10):
    b = np.minimum((p * k).astype(int), k - 1)
    return float(sum(abs(p[b == i].mean() - yy[b == i].mean()) * (b == i).mean() for i in range(k) if (b == i).any()))


def aurc(p, yy):
    conf = np.maximum(p, 1 - p); o = np.argsort(-conf, kind="stable")
    err = ((p[o] >= .5).astype(int) != yy[o]).astype(float)
    return float(np.mean(np.cumsum(err) / np.arange(1, len(err) + 1)))


def far_at(p, yy, c=0.40):
    conf = np.maximum(p, 1 - p); k = int(round(c * len(p))); o = np.argsort(-conf, kind="stable")[:k]
    return float(np.sum((p[o] >= .5) & (yy[o] == 0)) / max(1, (yy == 0).sum()))


def budget(p, b):
    conf = np.maximum(p, 1 - p); out = (p >= .5).astype(float)
    if b > 0:
        out[np.argsort(conf, kind="stable")[:b]] = np.nan
    return out


def mcc_f1(pred, yy):
    tp = np.sum((pred == 0) & (yy == 0)); fp = np.sum((pred == 0) & (yy == 1))
    fn = np.sum((pred == 1) & (yy == 0)); tn = np.sum((pred == 1) & (yy == 1))
    den = np.sqrt(float((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn)))
    pr = tp / (tp + fp) if tp + fp else 0.0; rc = tp / (tp + fn) if tp + fn else 0.0
    return ((tp * tn - fp * fn) / den if den else 0.0), (2 * pr * rc / (pr + rc) if pr + rc else 0.0)


def metrics(k, s):
    yy, rr, h = y[s], red[s], H[k][s]
    fa = np.sum((h == 1) & (yy == 0)); fr = np.sum((h == 0) & (yy == 1)); hr = np.sum(np.isnan(h)); rv = rr & (yy == 1)
    m = {"FAR": fa / max(1, (yy == 0).sum()), "FRR": fr / max(1, (yy == 1).sum()), "HRR": hr / len(yy),
         "FA": int(fa), "FR": int(fr), "HR": int(hr), "J(5,5)": (5 * fa + 5 * fr + hr) / len(yy),
         "J(10,3)": (10 * fa + 3 * fr + hr) / len(yy), "J(2,1)": (2 * fa + fr + hr) / len(yy),
         "bugrev_kept": np.sum(rv & (h != 0)) / max(1, rv.sum()), "auto_bug_det": np.sum(rv & (h == 1)) / max(1, rv.sum())}
    p = P.get(k)
    pred = (p[s] >= .5).astype(int) if p is not None else np.nan_to_num(h, nan=1).astype(int)
    m["MCC"], m["F1_invalid"] = mcc_f1(pred, yy)
    if p is not None and not np.isnan(p[s]).all():
        pp = p[s]
        m.update({"AURC": aurc(pp, yy), "FAR@0.40": far_at(pp, yy), "brier": float(np.mean((pp - yy) ** 2)), "ECE": ece(pp, yy)})
        hb = budget(pp, int(round(B_REVIEW * len(yy) / N)))
        m["FA@budget"], m["FR@budget"] = int(np.sum((hb == 1) & (yy == 0))), int(np.sum((hb == 0) & (yy == 1)))
    return m


rows = [{"slice": "all", "method": k, **metrics(k, np.arange(N))} for k in H]
for pj in sorted(set(D.project)):
    s = np.where(D.project.values == pj)[0]
    rows += [{"slice": pj, "method": k, **metrics(k, s)} for k in H]
T = pd.DataFrame(rows); T.to_csv(OUT / "metrics.csv", index=False)

ENDP = {"FAR@0.40": -1, "FAR": -1, "FRR": -1, "HRR": -1, "J(5,5)": -1, "AURC": -1, "MCC": +1}
MARGIN = {"FAR@0.40": .02, "FAR": .02, "FRR": .02, "HRR": .05, "J(5,5)": .10, "AURC": .01, "MCC": .05}
ub = np.unique(bug); idx = {b: np.where(bug == b)[0] for b in ub}
PRIMARY = "RAC-SEV" if POP == "e7" else "SEV"
others = [k for k in H if k not in (PRIMARY, "RR")]
pairs = [(PRIMARY, b) for b in others] + [("SEV", b) for b in others if b not in ("SEV", PRIMARY) and PRIMARY != "SEV"]
boots = []
samples = [np.concatenate([idx[b] for b in RNG.choice(ub, len(ub))]) for _ in range(a.bootstrap)]
cache = {}


def val(k, s_id, e):
    key = (k, s_id, e)
    if key not in cache:
        s = np.arange(N) if s_id < 0 else samples[s_id]
        cache[key] = metrics(k, s).get(e, np.nan)
    return cache[key]


for A, Bm in pairs:
    for e, sign in ENDP.items():
        obs = val(A, -1, e) - val(Bm, -1, e)
        if np.isnan(obs):
            continue
        ds = np.array([val(A, i, e) - val(Bm, i, e) for i in range(a.bootstrap)]); ds = ds[~np.isnan(ds)]
        p = min(1.0, 2 * min((1 + np.sum(ds <= 0)) / (len(ds) + 1), (1 + np.sum(ds >= 0)) / (len(ds) + 1)))
        boots.append({"A": A, "B": Bm, "endpoint": e, "better_if": "lower" if sign < 0 else "higher", "delta": obs,
                      "lo": np.percentile(ds, 2.5), "hi": np.percentile(ds, 97.5), "p_boot": p, "margin": MARGIN[e]})
BT = pd.DataFrame(boots); BT["p_holm"] = np.nan
for _, g in BT.groupby(["A", "B"]):
    o = g.p_boot.sort_values().index; run = 0.0
    for r, i in enumerate(o):
        run = max(run, min(1.0, (len(o) - r) * BT.at[i, "p_boot"])); BT.at[i, "p_holm"] = run


def verdict(r):
    fav = (r.hi < 0) if r.better_if == "lower" else (r.lo > 0)
    unfav = (r.lo > 0) if r.better_if == "lower" else (r.hi < 0)
    big = abs(r.delta) >= r.margin
    if fav and r.p_holm < .05 and big:
        return "A superior"
    if unfav and r.p_holm < .05 and big:
        return "A inferior"
    if (fav or unfav) and r.p_holm < .05:
        return "significant, below margin"
    return "inconclusive"


BT["verdict"] = BT.apply(verdict, axis=1)
BT.to_csv(OUT / "paired_bootstrap_holm.csv", index=False)
BT[["A", "B", "endpoint", "delta", "lo", "hi", "p_holm", "verdict"]].to_csv(OUT / "SUPERIORITY_MATRIX.csv", index=False)
json.dump({"population": POP, "n": N, "n_invalid": int((y == 0).sum()), "n_bug_revealing": int((red & (y == 1)).sum()),
           "n_bugs": int(len(ub)), "projects": sorted(set(D.project)), "status": STATUS, "review_budget": B_REVIEW,
           "primary_comparison": PRIMARY}, open(OUT / "summary.json", "w"), indent=1, default=float)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
print(T[T.slice == "all"].round(3).to_string(index=False))
print(BT[["A", "B", "endpoint", "delta", "lo", "hi", "p_holm", "verdict"]].round(3).to_string(index=False))
print(json.dumps(STATUS, indent=1))
