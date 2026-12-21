#!/usr/bin/env python3
"""External validation: models trained on GO-D4J/Lang, applied unchanged to
  (E1) GO-D4J/Math   - same schema, project held out (all evidence channels);
  (E2) Molinelli et al. ASE 2025 oracles via schema adapter - different schema, 93 projects,
       no build => static evidence only (requirement, assertion, CFG structure).
No threshold, calibration or hyper-parameter is re-tuned on external data.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "java-analyzer"), str(ROOT / "decision-engine"), str(ROOT / "experiments")]
from run_experiments import load, dedupe, components  # noqa: E402
from goengine import models as M  # noqa: E402
from goengine import metrics as MT  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--train", default=str(ROOT / "datasets/processed/lang"))
ap.add_argument("--seed", type=int, default=20261221)
ap.add_argument("--out", default=str(ROOT / "results"))
args = ap.parse_args()
out = Path(args.out)

train, _ = load([Path(args.train)])
train, _ = dedupe(train)
comp = components(train)
ytr = np.array([1 if i["label"] == "VALID" else 0 for i in train])
gtr = np.array([comp[i["bug"]] for i in train])

targets = {"E1_Math_D4J": ROOT / "datasets/processed/math",
           "E2_Molinelli_ASE25": ROOT / "datasets/processed/external_molinelli"}
VIEWS_FOR = {"E1_Math_D4J": ["X_execOnly", "B5_text", "B6_graph", "B7_full", "A1_noCFG", "A2_noReq", "A3_noExec",
                             "S_static", "S_static_noCFG"],
             "E2_Molinelli_ASE25": ["S_static", "S_static_noCFG", "B5_text"]}
fitted = {}
rows = []
for ds, path in targets.items():
    if not path.exists():
        continue
    test, log = load([path])
    test, ndup = dedupe(test)
    if not test:
        continue
    y = np.array([1 if i["label"] == "VALID" else 0 for i in test])
    bugs = np.array([i["bug"] for i in test])
    preds = {}
    if ds.startswith("E1"):
        preds["B1_passfail"] = (M.b1_passfail(test), None)
        preds["B2_coverage"] = (M.b2_coverage(test, M.fit_b2_coverage(train, ytr)), None)
        if all(i.get("mutation_score") is not None for i in test):
            preds["B3_mutation"] = (M.b3_mutation(test, M.fit_b3_mutation(train, ytr)), None)
    b4 = M.b4_rules(test)
    preds["B4_rules"] = (b4, None)
    for v in VIEWS_FOR[ds]:
        if v not in fitted:
            fitted[v] = M.ProbModel(view=v).fit(train, ytr, gtr, seed=args.seed)
        pm = fitted[v]
        p = pm.predict_proba(test)
        conf = np.maximum(p, 1 - p)
        yhat = np.where(conf >= pm.tau, (p >= 0.5).astype(float), np.nan)
        preds[v] = (yhat, p)
    for name, (yhat, p) in preds.items():
        m = MT.selective_metrics(y, yhat)
        m.pop("confusion")
        r = {"dataset": ds, "method": name, "n": len(y), "n_valid": int(y.sum()), "n_groups": len(set(bugs)), **m}
        if p is not None:
            r.update(brier=MT.brier(y, p), ece=MT.ece(y, p), aurc=MT.aurc(y, p),
                     risk_at_cov80=MT.risk_at_coverage(y, p, 0.8), full_cov_accuracy=float(np.mean((p >= 0.5) == y)))
            # bug-clustered CI on AURC
            lo, hi = MT.cluster_bootstrap(bugs, lambda ix: MT.aurc(y[ix], p[ix]), n_boot=500, seed=3)
            r["aurc_lo"], r["aurc_hi"] = lo, hi
        rows.append(r)
    print(ds, len(test), "instances", len(set(bugs)), "groups")
df = pd.DataFrame(rows)
(out / "tables").mkdir(parents=True, exist_ok=True)
df.to_csv(out / "tables/external_validation.csv", index=False)
print(df[["dataset", "method", "n", "decision_coverage", "selective_risk", "macro_f1", "false_acceptance_rate",
          "false_rejection_rate", "aurc", "full_cov_accuracy"]].round(3).to_string())
