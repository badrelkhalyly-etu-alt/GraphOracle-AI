#!/usr/bin/env python3
"""EXP-C1-03 — paired component bootstrap of SEV+RAC vs SEV on development OOF predictions, averaged over the three
repeats (development data only). Endpoints: AURC, FAR@0.40, AUC among failing oracles (red), AUC obs-vs-green."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "campaign/experiments"))
from exp_c1_semantic import far_at, aurc  # noqa: E402
P = pd.read_csv(ROOT / "campaign/results/EXP-C1-02/predictions.csv.gz")
A, B = "SEV+RAC", "SEV(text+SOEG+exec)"
def endpoints(g):
    y, p = g.y.values, g.p_valid.values; red = (g.exec_buggy != "P").values
    ob = ((g.exec_buggy == "P") & (((g.variant == "obs") & (g.y == 0)) | ((g.variant == "dev") & (g.y == 1)))).values
    return np.array([aurc(p, y), far_at(p, y), roc_auc_score(y[red], p[red]), roc_auc_score(y[ob], p[ob])])
names = ["AURC", "FAR@0.40", "AUC_red", "AUC_obs"]
sub = {(arm, r): g.set_index("instance_id").sort_index() for (arm, r), g in P[P.arm.isin([A, B])].groupby(["arm", "repeat"])}
comp = sub[(A, 0)].component.values; ids = sub[(A, 0)].index; uc = np.unique(comp); idx = {c: np.where(comp == c)[0] for c in uc}
def delta(sel):
    return np.mean([endpoints(sub[(A, r)].iloc[sel]) - endpoints(sub[(B, r)].loc[ids].iloc[sel]) for r in range(3)], axis=0)
obs = delta(np.arange(len(ids))); rng = np.random.default_rng(20261221); ds = []
for _ in range(1000):
    s = np.concatenate([idx[c] for c in rng.choice(uc, len(uc))])
    try: ds.append(delta(s))
    except ValueError: pass
ds = np.array(ds); res = {}
for j, n in enumerate(names):
    d = ds[:, j]; p = min(1, 2 * min((1 + (d <= 0).sum()) / (len(d) + 1), (1 + (d >= 0).sum()) / (len(d) + 1)))
    res[n] = {"delta": float(obs[j]), "ci": [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))], "p": float(p)}
ps = sorted(res, key=lambda k: res[k]["p"]); run = 0
for r_, k in enumerate(ps):
    run = max(run, min(1, (len(ps) - r_) * res[k]["p"])); res[k]["p_holm"] = run
out = ROOT / "campaign/results/EXP-C1-03"; out.mkdir(parents=True, exist_ok=True)
json.dump(res, open(out / "paired_SEV+RAC_vs_SEV_all_repeats.json", "w"), indent=1); print(json.dumps(res, indent=1))
