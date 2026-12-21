#!/usr/bin/env python3
"""EXP-S3-05 — Confirmatory evaluation on the fresh population E5 (Cli, Csv, Codec), pre-registered in
campaign/preregistration/E5_fresh_population.md. Frozen models only (hash-checked). Write-once.
"""
import hashlib
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "java-analyzer"), str(ROOT / "decision-engine"), str(ROOT / "experiments"),
                str(ROOT / "campaign/experiments")]
from run_experiments import load, dedupe  # noqa: E402
from goengine import models as M  # noqa: E402
from goengine import metrics as MT  # noqa: E402
import fusionlib  # noqa: E402,F401
from fusionlib import decide  # noqa: E402

OUT = ROOT / "campaign/results/EXP-S3-05"
if (OUT / "DONE").exists():
    sys.exit("E5 already opened once (write-once).")
OUT.mkdir(parents=True, exist_ok=True)
F3 = json.loads((ROOT / "campaign/models/FROZEN_S3.json").read_text())["candidate_S3"]
F2 = json.loads((ROOT / "campaign/models/FROZEN.json").read_text())["candidate_F_simplex"]
mods = {}
for name, meta in (("S3_candidate", F3), ("S2_F_simplex", F2)):
    f = ROOT / "campaign/models" / meta["file"]
    assert hashlib.sha256(f.read_bytes()).hexdigest() == meta["sha256"], f"{name} modified after freezing"
    mods[name] = pickle.loads(f.read_bytes())
v1 = M.ProbModel.load(ROOT / "models/tier1_b7_full.pkl")

insts, _ = load([ROOT / "datasets/processed_e5" / p for p in ("cli", "csv", "codec")])
n_raw = len(insts)
insts, n_dup = dedupe(insts)
y = np.array([1 if i["label"] == "VALID" else 0 for i in insts])
bug = np.array([i["bug"] for i in insts])
proj = np.array([i["project"] for i in insts])
red = np.array([i["exec_buggy"] in ("F", "E") for i in insts])


def matched(p, c=0.40):
    conf = np.maximum(p, 1 - p)
    k = int(round(c * len(p)))
    d = np.zeros(len(p), bool)
    d[np.argsort(-conf, kind="stable")[:k]] = True
    return np.where(d, (p >= 0.5).astype(float), np.nan)


P = {"S3_candidate": mods["S3_candidate"].predict_proba(insts), "S2_F_simplex": mods["S2_F_simplex"].predict_proba(insts),
     "v1_B7_full": v1.predict_proba(insts)}
eb = np.array([i["exec_buggy"] for i in insts])
policies = {
    ("S3_candidate", "matched_0.40"): matched(P["S3_candidate"]),
    ("S3_candidate", "class_specific"): decide("classwise", P["S3_candidate"], (F3["tau_V"], F3["tau_I"])),
    ("S2_F_simplex", "matched_0.40"): matched(P["S2_F_simplex"]),
    ("S2_F_simplex", "frozen_tau"): decide("fixed", P["S2_F_simplex"], F2["tau_fixed"]),
    ("v1_B7_full", "matched_0.40"): matched(P["v1_B7_full"]),
    ("v1_B7_full", "frozen_tau"): decide("fixed", P["v1_B7_full"], v1.tau),
    ("B1_passfail", "-"): np.where(eb == "P", 1.0, 0.0),
    ("always_retain_review", "-"): np.full(len(y), np.nan),
    ("always_VALID", "-"): np.ones(len(y)),
}


def metrics(yh, sel=None):
    s = np.ones(len(y), bool) if sel is None else sel
    yy, hh, rr = y[s], yh[s], red[s]
    ninv, nval = int((yy == 0).sum()), int((yy == 1).sum())
    rv = rr & (yy == 1)
    d = ~np.isnan(hh)
    return {"n": int(s.sum()), "n_invalid": ninv, "n_red_valid": int(rv.sum()),
            "coverage": float(d.mean()), "HRR": float(1 - d.mean()),
            "FAR": float(np.sum((hh == 1) & (yy == 0)) / ninv) if ninv else np.nan,
            "FRR": float(np.sum((hh == 0) & (yy == 1)) / nval) if nval else np.nan,
            "selective_risk": float(np.sum(d & (hh != yy)) / d.sum()) if d.sum() else np.nan,
            "bug_revealing_preserved": float(np.sum(rv & (hh != 0)) / rv.sum()) if rv.sum() else np.nan,
            "automatic_bug_detection": float(np.sum(rv & (hh == 1)) / rv.sum()) if rv.sum() else np.nan}


rows = []
rng = np.random.default_rng(20261221)
ub = np.unique(bug)
idx = {b: np.where(bug == b)[0] for b in ub}
boot = [np.concatenate([idx[b] for b in rng.choice(ub, len(ub))]) for _ in range(2000)]
for (m, rule), yh in policies.items():
    rec = {"method": m, "rule": rule, **metrics(yh)}
    if m in P:
        rec["AURC"] = MT.aurc(y, P[m])
        rec["brier"] = MT.brier(y, P[m])
    far = [np.sum((yh[s] == 1) & (y[s] == 0)) / max(1, (y[s] == 0).sum()) for s in boot]
    rec["FAR_lo"], rec["FAR_hi"] = np.percentile(far, [2.5, 97.5])
    for pj in np.unique(proj):
        mm = metrics(yh, proj == pj)
        rec[f"FAR_{pj}"], rec[f"FRR_{pj}"], rec[f"n_inv_{pj}"] = mm["FAR"], mm["FRR"], mm["n_invalid"]
    rows.append(rec)
R = pd.DataFrame(rows)
# paired primary-endpoint differences (matched coverage 0.40), bug-cluster bootstrap
pairs = []
A = policies[("S3_candidate", "matched_0.40")]
for comp in [("S2_F_simplex", "matched_0.40"), ("v1_B7_full", "matched_0.40")]:
    B = policies[comp]
    d = np.array([(np.sum((A[s] == 1) & (y[s] == 0)) - np.sum((B[s] == 1) & (y[s] == 0))) / max(1, (y[s] == 0).sum())
                  for s in boot])
    da = np.array([MT.aurc(y[s], P["S3_candidate"][s]) - MT.aurc(y[s], P[comp[0]][s]) for s in boot[:1000]])
    pairs.append({"comparison": f"S3_candidate - {comp[0]}", "dFAR@0.40": float(d.mean()),
                  "lo": float(np.percentile(d, 2.5)), "hi": float(np.percentile(d, 97.5)),
                  "dAURC": float(da.mean()), "dAURC_lo": float(np.percentile(da, 2.5)),
                  "dAURC_hi": float(np.percentile(da, 97.5))})
R.to_csv(OUT / "e5_results.csv", index=False)
pd.DataFrame(pairs).to_csv(OUT / "e5_paired.csv", index=False)
pd.DataFrame({"instance_id": [i["instance_id"] for i in insts], "project": proj, "bug": bug, "y": y,
              "exec_buggy": eb, "variant": [i["variant"] for i in insts], **{f"p_{k}": v for k, v in P.items()}}
             ).to_csv(OUT / "e5_predictions.csv.gz", index=False)
summary = {"n_raw": n_raw, "duplicates_removed": n_dup, "n": len(y), "n_bugs": len(ub),
           "per_project": {pj: int((proj == pj).sum()) for pj in np.unique(proj)},
           "frozen": {"S3": F3["sha256"], "S2": F2["sha256"]}}
(OUT / "DONE").write_text(json.dumps(summary, indent=1))
pd.set_option("display.width", 250)
print(json.dumps(summary, indent=1))
print(R[["method", "rule", "n", "n_invalid", "n_red_valid", "coverage", "FAR", "FAR_lo", "FAR_hi", "FRR",
         "selective_risk", "HRR", "bug_revealing_preserved", "automatic_bug_detection", "AURC"]].round(3).to_string())
print(pd.DataFrame(pairs).round(3).to_string())
