#!/usr/bin/env python3
"""Exploratory: score the CLI/CSV/Codec corpus (already opened) with the RAC-augmented verifier frozen after the
development cycles, and assemble the prediction table used by exp_confirmatory_benchmark.py --population e5.
The model is not modified; this population cannot confirm it."""
import pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / p) for p in ("java-analyzer", "decision-engine", "experiments", "campaign/experiments")]
from run_experiments import load, dedupe  # noqa: E402
from goengine import models as M  # noqa: E402
D = pd.read_csv(ROOT / "campaign/results/EXP-S3-05/e5_predictions.csv.gz")
insts, _ = load([ROOT / "datasets/processed_e5" / p for p in ("cli", "csv", "codec")]); insts, _ = dedupe(insts)
by = {i["instance_id"]: i for i in insts}; ins = [by[k] for k in D.instance_id]
m = pickle.loads((ROOT / "campaign/models/candidate_RAC_SEV.pkl").read_bytes())
D["p_RAC_SEV"] = m.predict_proba(ins, rac_cache=ROOT / "campaign/cache/rac_features.json")
dev, _ = load([ROOT / "datasets/processed/lang"]); dev, _ = dedupe(dev)
ytr = np.array([1 if i["label"] == "VALID" else 0 for i in dev])
D["d_COV"] = M.b2_coverage(ins, M.fit_b2_coverage(dev, ytr)); D["mutation_score"] = np.nan
out = ROOT / "campaign/results/EXP-E5-RAC"; out.mkdir(parents=True, exist_ok=True)
D.to_csv(out / "e5_predictions_with_rac.csv.gz", index=False); print("written", len(D))
