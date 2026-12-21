#!/usr/bin/env python3
"""Freeze the S3 candidate (text + SOEG + execution late fusion, class-specific thresholds) on all GO-D4J Lang.
Selection (development only): lowest pooled FAR at matched coverage 0.40 in EXP-S3-01; rule from EXP-S3-02."""
import hashlib
import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "java-analyzer"), str(ROOT / "decision-engine"), str(ROOT / "experiments"),
                str(ROOT / "campaign/experiments")]
from run_experiments import load, dedupe, components  # noqa: E402
from fusionlib import SOEGFusionModel  # noqa: E402

insts, _ = load([ROOT / "datasets/processed/lang"])
insts, _ = dedupe(insts)
comp = components(insts)
for i in insts:
    i["component"] = comp[i["bug"]]
y = np.array([1 if i["label"] == "VALID" else 0 for i in insts])
g = np.array([i["component"] for i in insts])
t0 = time.time()
m = SOEGFusionModel().fit(insts, y, g, seed=20261221)
f = ROOT / "campaign/models/candidate_S3_text_soeg_exec.pkl"
f.write_bytes(pickle.dumps(m))
meta = {"candidate_S3": {"file": f.name, "sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
                         "channels": ["B5_text", "SOEG", "X_execOnly"], "weights": m.weights,
                         "tau_V": m.tau_V, "tau_I": m.tau_I, "tau_fixed": m.tau_fixed, "soeg_family": m.soeg_family},
        "primary_rule": "matched coverage 0.40 (label-free) for the primary endpoint; class-specific thresholds for the operational policy",
        "selection_evidence": ["EXP-S3-01 (pooled FAR@0.40 0.052, lowest)", "EXP-S3-02 (class-specific rule selected)"],
        "frozen_at": time.strftime("%Y-%m-%d %H:%M:%S"), "seconds": round(time.time() - t0, 1),
        "comparators": ["campaign/models/candidate_F_simplex.pkl (S2)", "models/tier1_b7_full.pkl (v1)",
                        "B1 pass/fail", "always-retain-and-review", "always-VALID"]}
(ROOT / "campaign/models/FROZEN_S3.json").write_text(json.dumps(meta, indent=1))
print(json.dumps(meta, indent=1))
