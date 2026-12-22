#!/usr/bin/env python3
"""Open-weight LLM generation study (E6): pre-registered pooled analysis.

Protocol: campaign/preregistration/E6_llm_generation.md. Confirmatory population = oracles generated for Cli, Csv and
Codec prompts whose bug is not in corpus I (E5), pooled over the three generator families (Qwen2.5-Coder-7B,
DeepSeek-Coder-6.7B, Granite-8B-Code), scored once by the frozen configurations; the bugs shared with corpus I are
reported separately; Lang and Math prompts are development data and are reported descriptively only.
FAR is estimable when the population holds at least 10 invalid oracles. Paired cluster bootstrap by bug (B = 2000,
seed 20261221), p = (1 + #extreme) / (B + 1), Holm within each comparison's endpoint family.
Writes campaign/results/EXP-E6-CONF/{metrics.csv, paired_bootstrap_holm.csv, invalid_cells.csv, summary.json}.
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "campaign/experiments"), str(ROOT / "java-analyzer"), str(ROOT / "decision-engine"),
                str(ROOT / "experiments")]
from fusionlib import decide  # noqa: E402
from goengine import models as M  # noqa: E402
from run_experiments import dedupe, load  # noqa: E402

OUT = ROOT / "campaign/results/EXP-E6-CONF"
OUT.mkdir(parents=True, exist_ok=True)
F3 = json.loads((ROOT / "campaign/models/FROZEN_S3.json").read_text())["candidate_S3"]
F2 = json.loads((ROOT / "campaign/models/FROZEN.json").read_text())["candidate_F_simplex"]
TAU_V1 = 0.821168784505357
cv = M.ProbModel.load(ROOT / "models/tier1_b7_full.pkl")
lfv = pickle.loads((ROOT / "campaign/models/candidate_F_simplex.pkl").read_bytes())
sev = pickle.loads((ROOT / "campaign/models/candidate_S3_text_soeg_exec.pkl").read_bytes())
# bugs that contribute oracles to corpus I, in the "Cli-11" form used by the generated oracles (19 of the 55
# confirmatory prompt bugs, as registered in campaign/results/EXP-S4-03/e6_overlap_with_e5.json)
E5BUGS = {i["bug"] for i in dedupe(load([ROOT / "datasets/processed_e5" / p for p in ("cli", "csv", "codec")])[0])[0]}
BASE = ROOT / "results/genuine_llm_generation/processed"
FAMILIES = ("qwen", "deepseek", "granite")
B, SEED = 2000, 20261221


def population(projects, keep):
    out = []
    for fam in FAMILIES:
        for pr in projects:
            d = BASE / f"{fam}_{pr}"
            if not d.exists():
                continue
            insts, _ = load([d]); insts, _ = dedupe(insts)
            for i in insts:
                if keep(i):
                    i["family"] = fam
                    out.append(i)
    return out


def aurc(p, yy):
    conf = np.maximum(p, 1 - p); o = np.argsort(-conf, kind="stable")
    err = ((p[o] >= .5).astype(int) != yy[o]).astype(float)
    return float(np.mean(np.cumsum(err) / np.arange(1, len(err) + 1)))


def far_at(p, yy, c=0.40):
    conf = np.maximum(p, 1 - p); k = int(round(c * len(p))); o = np.argsort(-conf, kind="stable")[:k]
    return float(np.sum((p[o] >= .5) & (yy[o] == 0)) / max(1, (yy == 0).sum()))


def mcc(pred_valid, yy):
    tp = np.sum((pred_valid == 0) & (yy == 0)); fp = np.sum((pred_valid == 0) & (yy == 1))
    fn = np.sum((pred_valid == 1) & (yy == 0)); tn = np.sum((pred_valid == 1) & (yy == 1))
    den = np.sqrt(float((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn)))
    return float((tp * tn - fp * fn) / den) if den else 0.0


def metrics(h, p, yy, red):
    fa = np.sum((h == 1) & (yy == 0)); fr = np.sum((h == 0) & (yy == 1)); rv = red & (yy == 1)
    m = {"FAR": fa / max(1, (yy == 0).sum()), "FRR": fr / max(1, (yy == 1).sum()), "HRR": float(np.isnan(h).mean()),
         "J(5,5)": (5 * fa + 5 * fr + np.isnan(h).sum()) / len(yy),
         "bugrev_kept": np.sum(rv & (h != 0)) / max(1, rv.sum()), "auto_bug_det": np.sum(rv & (h == 1)) / max(1, rv.sum()),
         "FA": int(fa), "FR": int(fr), "HR": int(np.isnan(h).sum())}
    pv = (p >= .5).astype(int) if p is not None else np.nan_to_num(h, nan=1).astype(int)
    m["MCC"] = mcc(pv, yy)
    if p is not None:
        m["AURC"] = aurc(p, yy); m["FAR@0.40"] = far_at(p, yy)
    return m


def analyse(name, insts):
    y = np.array([1 if i["label"] == "VALID" else 0 for i in insts])
    red = np.array([i["exec_buggy"] in ("F", "E") for i in insts])
    bugs = np.array([i["bug"] for i in insts])
    P = {"CV": cv.predict_proba(insts), "LFV": lfv.predict_proba(insts), "SEV": sev.predict_proba(insts)}
    H = {"PF": np.where(red, 0.0, 1.0), "PF+R": np.where(red, np.nan, 1.0),
         "CV": decide("fixed", P["CV"], TAU_V1), "LFV": decide("fixed", P["LFV"], F2["tau_fixed"]),
         "SEV": decide("classwise", P["SEV"], (F3["tau_V"], F3["tau_I"]))}
    rows = [{"population": name, "method": k, "n": len(y), "n_invalid": int((y == 0).sum()),
             "n_bug_revealing": int((red & (y == 1)).sum()), "n_bugs": len(set(bugs)),
             **metrics(H[k], P.get(k), y, red)} for k in H]
    ub = np.array(sorted(set(bugs))); idx = {b: np.where(bugs == b)[0] for b in ub}
    rng = np.random.default_rng(SEED)
    draws = [np.concatenate([idx[b] for b in rng.choice(ub, len(ub))]) for _ in range(B)]
    tests = []
    for other in ("PF", "PF+R", "CV", "LFV"):
        eps = ["FAR", "FRR", "HRR", "J(5,5)", "MCC"] + (["AURC", "FAR@0.40"] if other in P else [])
        base = {e: metrics(H["SEV"], P["SEV"], y, red)[e] - metrics(H[other], P.get(other), y, red)[e] for e in eps}
        boot = {e: [] for e in eps}
        for s in draws:
            a = metrics(H["SEV"][s], P["SEV"][s], y[s], red[s]); b = metrics(H[other][s], (P[other][s] if other in P else None), y[s], red[s])
            for e in eps:
                boot[e].append(a[e] - b[e])
        res = []
        for e in eps:
            bt = np.array(boot[e]); d = base[e]
            ext = np.sum(np.abs(bt - bt.mean()) >= abs(d)) if d != 0 else B
            res.append({"population": name, "A": "SEV", "B": other, "endpoint": e, "delta": d,
                        "lo": float(np.percentile(bt, 2.5)), "hi": float(np.percentile(bt, 97.5)),
                        "p": float((1 + ext) / (B + 1))})
        order = np.argsort([r["p"] for r in res]); m_ = len(res); running = 0.0
        for rank, j in enumerate(order):
            running = max(running, min(1.0, (m_ - rank) * res[j]["p"])); res[j]["p_holm"] = running
        better_low = {"FAR", "FRR", "HRR", "J(5,5)", "AURC", "FAR@0.40"}
        for r in res:
            sig = r["p_holm"] < 0.05 and (r["lo"] > 0 or r["hi"] < 0)
            good = (r["delta"] < 0) if r["endpoint"] in better_low else (r["delta"] > 0)
            r["verdict"] = ("A superior" if good else "A inferior") if sig else "inconclusive"
        tests += res
    cells = pd.Series([i.get("label_cell") for i, yy in zip(insts, y) if yy == 0]).value_counts().to_dict()
    return rows, tests, cells


ALL_ROWS, ALL_TESTS, CELLS = [], [], {}
specs = {"E6-conf (Cli, Csv, Codec; bugs not in corpus I)": (("Cli", "Csv", "Codec"), lambda i: i["bug"] not in E5BUGS),
         "E6-conf overlap (bugs also in corpus I)": (("Cli", "Csv", "Codec"), lambda i: i["bug"] in E5BUGS),
         "E6-dev (Lang, Math; development data)": (("Lang", "Math"), lambda i: True)}
for name, (projects, keep) in specs.items():
    insts = population(projects, keep)
    if not insts:
        CELLS[name] = "empty"; continue
    r, t, c = analyse(name, insts)
    ALL_ROWS += r; ALL_TESTS += t; CELLS[name] = c
pd.DataFrame(ALL_ROWS).to_csv(OUT / "metrics.csv", index=False)
pd.DataFrame(ALL_TESTS).to_csv(OUT / "paired_bootstrap_holm.csv", index=False)
pd.DataFrame([{"population": k, "cells": json.dumps(v)} for k, v in CELLS.items()]).to_csv(OUT / "invalid_cells.csv", index=False)
(OUT / "summary.json").write_text(json.dumps({"protocol": "campaign/preregistration/E6_llm_generation.md",
                                              "bootstrap": B, "seed": SEED, "invalid_cells": CELLS}, indent=1))
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(pd.DataFrame(ALL_ROWS).round(3).to_string(index=False))
print(pd.DataFrame(ALL_TESTS).round(3).to_string(index=False))
print(json.dumps(CELLS, indent=1))
