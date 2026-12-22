#!/usr/bin/env python3
"""EXP-C3-01 — Development cycle 3: final ablation under the frozen operational rule (class-specific thresholds,
per-class selective risk <= 0.10, the rule used by the semantic-evidence verifier), thresholds cross-fitted on the
other folds' out-of-fold predictions. DEVELOPMENT DATA ONLY (EXP-C1-02 predictions)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "campaign/experiments"))
from fusionlib import classwise_thresholds  # noqa: E402
P = pd.read_csv(ROOT / "campaign/results/EXP-C1-02/predictions.csv.gz")
rows = []
for (arm, r), g in P.groupby(["arm", "repeat"]):
    h = np.full(len(g), np.nan)
    for k in g.fold.unique():
        te = (g.fold == k).values
        tv, ti = classwise_thresholds(g.p_valid.values[~te], g.y.values[~te])
        p = g.p_valid.values[te]; h[te] = np.where(p >= tv, 1.0, np.where(1 - p >= ti, 0.0, np.nan))
    y = g.y.values; red = (g.exec_buggy != "P").values
    rows.append({"arm": arm, "repeat": r, "HRR": np.mean(np.isnan(h)), "FA": np.sum((h == 1) & (y == 0)),
                 "FR": np.sum((h == 0) & (y == 1)), "FAR": np.sum((h == 1) & (y == 0)) / np.sum(y == 0),
                 "bugrev_kept": np.sum(red & (y == 1) & (h != 0)) / np.sum(red & (y == 1)),
                 "auto_bug_det": np.sum(red & (y == 1) & (h == 1)) / np.sum(red & (y == 1))})
R = pd.DataFrame(rows); out = ROOT / "campaign/results/EXP-C3-01"; out.mkdir(parents=True, exist_ok=True)
R.to_csv(out / "per_repeat.csv", index=False)
print(R.groupby("arm").mean(numeric_only=True).drop(columns="repeat").round(3).to_string())
