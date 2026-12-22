#!/usr/bin/env python3
"""EXP-C1-01 — Root-cause audit on DEVELOPMENT data only (GO-D4J out-of-fold predictions of EXP-S3-01; no E5/E6/E7 label).
Questions: (1) why so much human review; (2) which invalid oracles escape; (3) text/graph redundancy;
(4) why implementation-derived ('obs') oracles are not detected."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "campaign/experiments")]
from fusionlib import decide  # noqa: E402

OUT = ROOT / "campaign/results/EXP-C1-01"; OUT.mkdir(parents=True, exist_ok=True)
F3 = json.loads((ROOT / "campaign/models/FROZEN_S3.json").read_text())["candidate_S3"]
D = pd.read_csv(ROOT / "campaign/results/EXP-S3-01/predictions.csv.gz")
S = D[D.method == "F_integrated(E+D+exec)"].copy()
S["dec"] = decide("classwise", S.p_valid.values, (F3["tau_V"], F3["tau_I"]))
S["cell"] = S.exec_buggy.str.replace("E", "F") + np.where(S.y == 1, "valid", "invalid")
S["action"] = np.where(np.isnan(S.dec), "REVIEW", np.where(S.dec == 1, "ACCEPT", "REJECT"))
res = {}
# (1) review: who is reviewed, by variant and by outcome
rv = S.groupby(["variant", "exec_buggy", "y"]).action.value_counts(normalize=True).unstack(fill_value=0).round(3)
rv["n"] = S.groupby(["variant", "exec_buggy", "y"]).size() / 3
rv.to_csv(OUT / "actions_by_variant.csv")
green_valid = (S.exec_buggy == "P") & (S.y == 1)
res["HRR"] = float((S.action == "REVIEW").mean())
res["share_of_reviews_that_are_green_valid"] = float(((S.action == "REVIEW") & green_valid).sum() / (S.action == "REVIEW").sum())
res["share_of_reviews_that_are_red_valid"] = float(((S.action == "REVIEW") & (S.exec_buggy != "P") & (S.y == 1)).sum() / (S.action == "REVIEW").sum())
res["share_of_reviews_that_are_invalid"] = float(((S.action == "REVIEW") & (S.y == 0)).sum() / (S.action == "REVIEW").sum())
# what limits tau_V: p distribution of green-valid vs green-invalid ('obs' mostly)
gi = (S.exec_buggy == "P") & (S.y == 0)
res["p_quantiles_green_valid"] = S.p_valid[green_valid].quantile([.1, .25, .5, .75, .9]).round(3).tolist()
res["p_quantiles_green_invalid"] = S.p_valid[gi].quantile([.1, .25, .5, .75, .9]).round(3).tolist()
res["green_invalid_by_variant"] = S[gi].variant.value_counts().div(3).to_dict()
# (2) escapes
esc = S[(S.action == "ACCEPT") & (S.y == 0)]
res["accepted_invalid_by_variant"] = esc.variant.value_counts().div(3).to_dict()
# (3) redundancy text vs SOEG/graph: correlation of channel scores
piv = D.pivot_table(index=["repeat", "instance_id"], columns="method", values="p_valid")
res["corr_text_soeg"] = float(piv["E_text+exec"].corr(piv["D_SOEG+exec"]))
res["corr_text_globalcfg"] = float(piv["E_text+exec"].corr(piv["A_globalCFG+exec"]))
# (4) obs detectability per method (AUC of obs vs green developer oracles)
from sklearn.metrics import roc_auc_score
rows = []
for m, g in D.groupby("method"):
    sel = (g.exec_buggy == "P") & (((g.variant == "obs") & (g.y == 0)) | ((g.variant == "dev") & (g.y == 1)))
    if g[sel].y.nunique() == 2:
        rows.append({"method": m, "AUC_obs_vs_green_dev": roc_auc_score(g[sel].y, g[sel].p_valid)})
pd.DataFrame(rows).to_csv(OUT / "obs_detectability.csv", index=False)
res["obs_auc"] = {r["method"]: round(r["AUC_obs_vs_green_dev"], 3) for r in rows}
(OUT / "audit.json").write_text(json.dumps(res, indent=1, default=float))
print(json.dumps(res, indent=1, default=float))
print(rv.to_string())
