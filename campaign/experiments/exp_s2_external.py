#!/usr/bin/env python3
"""EXP-S2-05 — Single external evaluation of the FROZEN candidate (campaign/models/FROZEN.json) and references.

Populations (never merged): E1 GitBug-Java executed developer oracles (valid only), E3b genuine LLM-generated
oracles on Commons Math (executed labels), E4 constructed challenge variants of E1 (labels constructed, not executed),
E1-Math (GO-D4J Math, executed, development-inspected: reported for continuity only).
Models: candidate F_simplex (3 channels), ablation F_simplex_noGraph, v1 B7_full (frozen file), B1 pass/fail,
B-majority (always VALID). Rules: fixed tau (frozen), crc-form tau (frozen), and matched coverage 0.40 (label-free:
the 40 % most confident oracles of each population are decided). Run ONCE; the output directory is write-once.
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
from run_experiments import load  # noqa: E402
from goengine import models as M  # noqa: E402
from goengine import metrics as MT  # noqa: E402
import fusionlib  # noqa: E402,F401  (needed to unpickle LateFusionModel)

OUT = ROOT / "campaign/results/EXP-S2-05"
if (OUT / "DONE").exists():
    sys.exit("EXP-S2-05 already executed: the confirmatory populations are opened once (DECISIONS D2).")
OUT.mkdir(parents=True, exist_ok=True)
frozen = json.loads((ROOT / "campaign/models/FROZEN.json").read_text())
models = {}
for name in ("candidate_F_simplex", "ablation_F_simplex_noGraph"):
    f = ROOT / "campaign/models" / frozen[name]["file"]
    assert hashlib.sha256(f.read_bytes()).hexdigest() == frozen[name]["sha256"], "frozen model modified"
    models[name] = (pickle.loads(f.read_bytes()), frozen[name])
b7 = M.ProbModel.load(ROOT / "models/tier1_b7_full.pkl")


def jload(path):
    return [i for f in sorted(Path(path).glob("*.json")) for i in json.loads(f.read_text()).get("instances", [])]


POPS = {
    "E1_gitbug": jload(ROOT / "datasets/processed/external_gitbug"),
    "E3b_llm_math": jload(ROOT / "datasets/processed/llm_math"),
    "E4_challenge": jload(ROOT / "datasets/processed/external_gitbug_e4"),
    "E1_math_dev": load([ROOT / "datasets/processed/math"])[0],
}
for k, v in POPS.items():
    for i in v:
        i.setdefault("coverage", {})
        i.setdefault("population", k)


def decide_conf(p, tau):
    conf = np.maximum(p, 1 - p)
    return np.where(conf >= tau, (p >= 0.5).astype(float), np.nan)


def matched(p, c=0.40):
    conf = np.maximum(p, 1 - p)
    k = int(round(c * len(p)))
    dec = np.zeros(len(p), bool)
    dec[np.argsort(-conf, kind="stable")[:k]] = True
    return np.where(dec, (p >= 0.5).astype(float), np.nan)


rows, preds = [], []
for pop, insts in POPS.items():
    if not insts:
        continue
    y = np.array([1 if i["label"] == "VALID" else 0 for i in insts])
    cl = np.array([i["project"] if pop.startswith(("E1_gitbug", "E4")) else i["bug"] for i in insts])
    P = {}
    for name, (m, meta) in models.items():
        p = m.predict_proba(insts)
        P[name] = {"p": p, "fixed": decide_conf(p, meta["tau_fixed"]), "crc": decide_conf(p, meta["tau_crc"]),
                   "cov040": matched(p)}
    p = b7.predict_proba(insts)
    P["v1_B7_full"] = {"p": p, "fixed": decide_conf(p, b7.tau), "cov040": matched(p)}
    eb = np.array([i["exec_buggy"] for i in insts])
    P["B1_passfail"] = {"p": None, "fixed": np.where(eb == "P", 1.0, np.where(np.isin(eb, ["F", "E"]), 0.0, np.nan))}
    P["B_majority"] = {"p": None, "fixed": np.ones(len(y))}
    for name, d in P.items():
        for rule, yh in d.items():
            if rule == "p":
                continue
            m_ = MT.selective_metrics(y, yh)
            conf = m_.pop("confusion")
            n_inv, n_val = int((y == 0).sum()), int((y == 1).sum())
            acc_inv = int(np.sum((yh == 1) & (y == 0)))
            rec = {"population": pop, "method": name, "rule": rule, "n": len(y), "n_valid": n_val,
                   "n_invalid": n_inv, "n_clusters": len(set(cl)), "accepted_invalid": acc_inv,
                   "rejected_valid": int(np.sum((yh == 0) & (y == 1))), "decided": int(np.sum(~np.isnan(yh))),
                   **{k: v for k, v in m_.items()}}
            if n_inv < 10:
                rec["false_acceptance_rate"] = np.nan  # not estimable (DECISIONS D3)
            if d["p"] is not None and n_inv >= 10 and n_val >= 10:
                rec["aurc"] = MT.aurc(y, d["p"])
                rec["brier"] = MT.brier(y, d["p"])
            # cluster (project / bug) bootstrap for FRR and FAR
            rng = np.random.default_rng(20261221)
            uc = np.unique(cl)
            idx = {c: np.where(cl == c)[0] for c in uc}
            frr, far = [], []
            for _ in range(1000):
                sel = np.concatenate([idx[c] for c in rng.choice(uc, len(uc))])
                yy, hh = y[sel], yh[sel]
                if (yy == 1).any():
                    frr.append(np.sum((hh == 0) & (yy == 1)) / (yy == 1).sum())
                if (yy == 0).sum() >= 10:
                    far.append(np.sum((hh == 1) & (yy == 0)) / (yy == 0).sum())
            if frr:
                rec.update(frr_lo=np.percentile(frr, 2.5), frr_hi=np.percentile(frr, 97.5))
            if far and n_inv >= 10:
                rec.update(far_lo=np.percentile(far, 2.5), far_hi=np.percentile(far, 97.5))
            # project-macro rates for E1 (each project weighs equally)
            if pop.startswith("E1_gitbug"):
                pr = [np.sum((yh[ix] == 0)) / len(ix) for ix in idx.values()]
                ac = [np.sum((yh[ix] == 1)) / len(ix) for ix in idx.values()]
                rec.update(project_macro_rejection=float(np.mean(pr)), project_macro_acceptance=float(np.mean(ac)))
                rev = np.array([bool(i.get("bug_revealing_method")) for i in insts])
                rec.update(n_revealing=int(rev.sum()), revealing_accepted=int(np.sum(yh[rev] == 1)),
                           revealing_rejected=int(np.sum(yh[rev] == 0)), revealing_review=int(np.sum(np.isnan(yh[rev]))))
            rows.append(rec)
        for k, i in enumerate(insts):
            if d.get("p") is not None:
                preds.append({"population": pop, "method": name, "instance_id": i["instance_id"], "cluster": cl[k],
                              "y": int(y[k]), "exec_buggy": i["exec_buggy"], "variant": i.get("variant", ""),
                              "p_valid": float(d["p"][k])})
R = pd.DataFrame(rows)
R.to_csv(OUT / "external_results.csv", index=False)
pd.DataFrame(preds).to_csv(OUT / "external_predictions.csv.gz", index=False)
(OUT / "DONE").write_text(json.dumps({"frozen": {k: v[1]["sha256"] for k, v in models.items()},
                                      "populations": {k: len(v) for k, v in POPS.items()}}, indent=1))
pd.set_option("display.width", 250)
cols = ["population", "method", "rule", "n", "n_invalid", "decision_coverage", "selective_risk",
        "false_acceptance_rate", "far_lo", "far_hi", "false_rejection_rate", "frr_lo", "frr_hi", "human_review_rate", "aurc"]
print(R[[c for c in cols if c in R.columns]].round(3).to_string())
