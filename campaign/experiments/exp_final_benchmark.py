#!/usr/bin/env python3
"""EXP-F-01 — Final comparative benchmark on equivalent instances (frozen protocol:
campaign/preregistration/F_advanced_benchmark.md).

Groups (paper names in brackets):
  B1 pass/fail filtering                    [PF]
  B2 coverage-based assessment (Lang-fitted) [COV]   (mutation: not available on E5, see protocol)
  B3 original GraphOracle-AI                 [CV]    frozen models/tier1_b7_full.pkl
  B4 late evidence fusion                    [LFV]   frozen campaign/models/candidate_F_simplex
  B5 pretrained code encoder + head          [ENC]   Colab notebook 09   -> results/advanced_comparisons/B5_*
  B6 semantic entailment (NLI)               [NLI]   Colab notebook 09   -> results/advanced_comparisons/B6_*
  B7 open-weight LLM-as-a-Judge              [JUDGE] Colab notebook 11   -> results/advanced_comparisons/B7_*
  B8 semantic-evidence verifier              [SEV]   frozen campaign/models/candidate_S3
Competitor predictions produced elsewhere are read, never generated here; a missing file is reported as
NOT EXECUTED. Nothing is tuned on E5. Latency of local models is measured here on CPU (scoring only, features cached).
"""
import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "campaign/experiments"), str(ROOT / "java-analyzer"), str(ROOT / "decision-engine"),
                str(ROOT / "experiments")]
from fusionlib import decide  # noqa: E402
from goengine import models as M  # noqa: E402
from run_experiments import load, dedupe  # noqa: E402

OUT = ROOT / "campaign/results/EXP-F-01"
OUT.mkdir(parents=True, exist_ok=True)
ADV = ROOT / "results/advanced_comparisons"
RNG = np.random.default_rng(20261221)
NB = 2000

D = pd.read_csv(ROOT / "campaign/results/EXP-S3-05/e5_predictions.csv.gz")
F3 = json.loads((ROOT / "campaign/models/FROZEN_S3.json").read_text())["candidate_S3"]
F2 = json.loads((ROOT / "campaign/models/FROZEN.json").read_text())["candidate_F_simplex"]
TAU_V1 = 0.821168784505357
y = D.y.values
red = D.exec_buggy.isin(["F", "E"]).values
bug = D.bug.values
proj = D.project.values
N = len(y)

# ---------------- B2 coverage, fitted on the development corpus only
train, _ = load([ROOT / "datasets/processed/lang"])
train, _ = dedupe(train)
ytr = np.array([1 if i["label"] == "VALID" else 0 for i in train])
test, _ = load([ROOT / "datasets/processed_e5" / p for p in ("cli", "csv", "codec")])
test, _ = dedupe(test)
byid = {i["instance_id"]: i for i in test}
assert all(k in byid for k in D.instance_id), "E5 instance mismatch"
insts = [byid[k] for k in D.instance_id]
tau_cov = M.fit_b2_coverage(train, ytr)
cov = np.array([M.coverage_ratio(i) for i in insts])

# ---------------- latency of frozen local models (CPU, scoring only, 5 repetitions)
lat = {}
try:
    sev = pickle.loads((ROOT / "campaign/models/candidate_S3_text_soeg_exec.pkl").read_bytes())
    lfv = pickle.loads((ROOT / "campaign/models/candidate_F_simplex.pkl").read_bytes())
    cv = M.ProbModel.load(ROOT / "models/tier1_b7_full.pkl")
    for name, m in (("CV", cv), ("LFV", lfv), ("SEV", sev)):
        ts = []
        for _ in range(5):
            t0 = time.perf_counter(); m.predict_proba(insts); ts.append(time.perf_counter() - t0)
        lat[name] = 1000 * np.median(ts) / N
except Exception as e:  # pragma: no cover
    print("latency not measured:", e)

P = {"CV": D.p_v1_B7_full.values, "LFV": D.p_S2_F_simplex.values, "SEV": D.p_S3_candidate.values}
H = {"PF": np.where(red, 0.0, 1.0),
     "COV": M.b2_coverage(insts, tau_cov).astype(float),
     "CV": decide("fixed", P["CV"], TAU_V1),
     "LFV": decide("fixed", P["LFV"], F2["tau_fixed"]),
     "SEV": decide("classwise", P["SEV"], (F3["tau_V"], F3["tau_I"])),
     "RR": np.full(N, np.nan),
     "PF+R": np.where(red, np.nan, 1.0)}
STATUS = {k: "executed (local, frozen)" for k in H}

# ---------------- competitor predictions produced by notebooks (read-only)
for tag in ("B5_encoder_frozen_head", "B5_encoder_finetuned", "B6_nli", "B7_judge_qwen", "B7_judge_deepseek",
            "B7_judge_granite", "B7_judge_qwen_small_cpu"):
    f = ADV / tag / "e5_predictions.csv"
    if not f.exists():
        STATUS[tag] = "NOT EXECUTED (model hub unreachable here; run notebook 09/11 on Colab)"
        continue
    ri = json.loads((f.parent / "RUN_INFO.json").read_text()) if (f.parent / "RUN_INFO.json").exists() else {}
    if ri.get("backend") != "hf" or ri.get("limited_debug_run"):
        STATUS[tag] = "REFUSED (mock backend, debug-limited run or missing RUN_INFO.json)"; continue
    C = pd.read_csv(f).set_index("instance_id").reindex(D.instance_id)
    if C.p_valid.isna().all() and "verdict" not in C:
        STATUS[tag] = "file present but empty"; continue
    P[tag] = C.p_valid.values
    if "decision" in C:   # ACCEPT / REJECT / REVIEW as produced by the frozen rule of the notebook
        H[tag] = C.decision.map({"ACCEPT": 1.0, "REJECT": 0.0}).astype(float).values
    STATUS[tag] = "executed (Colab), read from " + str(f.relative_to(ROOT))
    if "latency_ms" in C:
        lat[tag] = float(np.nanmedian(C.latency_ms))


def ece(p, yy, k=10):
    b = np.minimum((p * k).astype(int), k - 1)
    return float(sum(abs(p[b == i].mean() - yy[b == i].mean()) * (b == i).mean() for i in range(k) if (b == i).any()))


def aurc(p, yy):
    conf = np.maximum(p, 1 - p); o = np.argsort(-conf, kind="stable")
    err = ((p[o] >= 0.5).astype(int) != yy[o]).astype(float)
    return float(np.mean(np.cumsum(err) / np.arange(1, len(err) + 1)))


def full_cov(pred, yy, p=None):
    tp = np.sum((pred == 0) & (yy == 0)); fp = np.sum((pred == 0) & (yy == 1))
    fn = np.sum((pred == 1) & (yy == 0)); tn = np.sum((pred == 1) & (yy == 1))
    prec_i = tp / (tp + fp) if tp + fp else np.nan; rec_i = tp / (tp + fn) if tp + fn else np.nan
    f1_i = 2 * prec_i * rec_i / (prec_i + rec_i) if prec_i + rec_i else 0.0
    prec_v = tn / (tn + fn) if tn + fn else np.nan; rec_v = tn / (tn + fp) if tn + fp else np.nan
    f1_v = 2 * prec_v * rec_v / (prec_v + rec_v) if prec_v + rec_v else 0.0
    den = np.sqrt(float((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn)))
    r = {"accuracy": (tp + tn) / len(yy), "balanced_accuracy": np.nanmean([rec_i, rec_v]),
         "macro_F1": np.mean([f1_i, f1_v]), "invalid_precision": prec_i, "invalid_recall": rec_i,
         "invalid_F1": f1_i, "MCC": (tp * tn - fp * fn) / den if den else 0.0}
    if p is not None:
        r.update({"brier": float(np.mean((p - yy) ** 2)), "ECE": ece(p, yy), "AURC": aurc(p, yy)})
    return r


def selective(h, yy, rr):
    acc = ~np.isnan(h); rv = rr & (yy == 1)
    fa = np.sum((h == 1) & (yy == 0)); fr = np.sum((h == 0) & (yy == 1))
    return {"coverage": acc.mean(), "selective_risk": (fa + fr) / acc.sum() if acc.sum() else np.nan,
            "FAR": fa / max(1, (yy == 0).sum()), "FRR": fr / max(1, (yy == 1).sum()), "HRR": 1 - acc.mean(),
            "FA": int(fa), "FR": int(fr), "HR": int((~acc).sum()),
            "bug_revealing_preserved": np.sum(rv & (h != 0)) / max(1, rv.sum()),
            "auto_bug_detection": np.sum(rv & (h == 1)) / max(1, rv.sum())}


def matched_far(p, yy, c=0.40):
    conf = np.maximum(p, 1 - p); k = int(round(c * len(p)))
    o = np.argsort(-conf, kind="stable")[:k]
    return float(np.sum((p[o] >= 0.5) & (yy[o] == 0)) / max(1, (yy == 0).sum()))


B_REVIEW = int(np.isnan(H["SEV"]).sum())   # review budget of the frozen SEV operating point (148 on E5)


def budget(p, b):
    """Matched review budget: the b least-confident oracles go to review, the rest follow p >= 0.5."""
    conf = np.maximum(p, 1 - p); out = (p >= 0.5).astype(float)
    if b > 0:
        out[np.argsort(conf, kind="stable")[:b]] = np.nan
    return out


def evaluate(sel):
    rows = []
    for k, h in H.items():
        r = {"method": k}
        p = P.get(k)
        if p is not None and not np.isnan(p[sel]).all():
            r.update(full_cov((p[sel] >= 0.5).astype(int), y[sel], p[sel]))
            r["FAR@0.40"] = matched_far(p[sel], y[sel])
            hb = budget(p[sel], B_REVIEW if len(sel) == N else int(round(B_REVIEW * len(sel) / N)))
            r["FA@review148"] = int(np.sum((hb == 1) & (y[sel] == 0))); r["FR@review148"] = int(np.sum((hb == 0) & (y[sel] == 1)))
        elif k in ("PF", "COV"):
            r.update(full_cov(h[sel].astype(int), y[sel]))
        r.update(selective(h[sel], y[sel], red[sel]))
        r["latency_ms_per_oracle"] = lat.get(k, 0.0 if k in ("PF", "PF+R", "RR", "COV") else np.nan)
        rows.append(r)
    return pd.DataFrame(rows)


ALL = evaluate(np.arange(N)); ALL.insert(0, "slice", "E5 all")
parts = [ALL]
for pj in sorted(set(proj)):
    s = np.where(proj == pj)[0]; T = evaluate(s); T.insert(0, "slice", f"E5 {pj}"); parts.append(T)
TAB = pd.concat(parts)
TAB.to_csv(OUT / "metrics_by_method_and_project.csv", index=False)

# ---------------- paired cluster-bootstrap (by bug) against SEV and against PF, Holm-corrected
ub = np.unique(bug); idx = {b: np.where(bug == b)[0] for b in ub}
endpoints = ["FAR@0.40", "AURC", "invalid_F1", "MCC", "FAR", "FRR"]


def stat(k, s, e):
    p = P.get(k); h = H[k]
    if e == "FAR@0.40": return matched_far(p[s], y[s]) if p is not None else np.nan
    if e == "AURC": return aurc(p[s], y[s]) if p is not None else np.nan
    if e in ("invalid_F1", "MCC"):
        pr = (p[s] >= 0.5).astype(int) if p is not None else h[s].astype(int)
        return full_cov(pr, y[s])[e]
    return selective(h[s], y[s], red[s])[e]


comps = [(a, b) for a in ("SEV",) for b in ("CV", "LFV", "COV", "PF") ] + \
        [(a, "PF") for a in ("CV", "LFV")] + [(t, "SEV") for t in P if t.startswith("B")]
boot = []
for a, b in comps:
    for e in endpoints:
        if a not in H or b not in H:
            continue
        obs = stat(a, np.arange(N), e) - stat(b, np.arange(N), e)
        if np.isnan(obs):
            continue
        ds = []
        for _ in range(NB):
            s = np.concatenate([idx[x] for x in RNG.choice(ub, len(ub))])
            ds.append(stat(a, s, e) - stat(b, s, e))
        ds = np.array(ds)
        # finite-resampling correction (Davison & Hinkley): a bootstrap p-value is never smaller than 1/(B+1)
        ds = ds[~np.isnan(ds)]; B = len(ds)
        pval = min(1.0, 2 * min((1 + np.sum(ds <= 0)) / (B + 1), (1 + np.sum(ds >= 0)) / (B + 1)))
        boot.append({"A": a, "B": b, "endpoint": e, "delta": obs, "lo": np.nanpercentile(ds, 2.5),
                     "hi": np.nanpercentile(ds, 97.5), "p_boot": pval})
BT = pd.DataFrame(boot)
# Holm correction within each comparison family (one family per (A,B) pair)
BT["p_holm"] = np.nan
for (a, b), g in BT.groupby(["A", "B"]):
    o = g.p_boot.sort_values().index; m = len(o); run = 0.0
    for r, i in enumerate(o):
        run = max(run, min(1.0, (m - r) * BT.at[i, "p_boot"])); BT.at[i, "p_holm"] = run
BT.to_csv(OUT / "paired_bootstrap_holm.csv", index=False)
json.dump({"status": STATUS, "review_budget_matched": B_REVIEW,
           "p_value": "two-sided bootstrap, (1 + #extreme)/(B + 1), Holm within each pair family", "tau_coverage_fit_on_dev": float(tau_cov), "n": int(N), "n_invalid": int((y == 0).sum()),
           "n_bugs": int(len(ub)), "bootstrap": NB, "latency_ms": lat,
           "note": "B2 mutation scores were not computed for E5 (GO_MUTANTS=0 at build; documented in protocol)."},
          open(OUT / "summary.json", "w"), indent=1, default=float)
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
print(ALL.round(3).to_string(index=False))
print(BT.round(3).to_string(index=False))
print(json.dumps(STATUS, indent=1)); print("latency", lat)
