#!/usr/bin/env python3
"""Freeze the configuration retained by the final development cycles (RAC-augmented semantic-evidence verifier)
on all GO-D4J Lang development oracles, before the unseen-project confirmatory corpus is opened."""
import hashlib, json, pickle, sys, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / p) for p in ("java-analyzer", "decision-engine", "experiments", "campaign/experiments")]
from run_experiments import load, dedupe, components  # noqa: E402
from fusionlib import RACSEVFusionModel  # noqa: E402
insts, _ = load([ROOT / "datasets/processed/lang"]); insts, _ = dedupe(insts)
comp = components(insts)
for i in insts:
    i["component"] = comp[i["bug"]]
y = np.array([1 if i["label"] == "VALID" else 0 for i in insts]); g = np.array([i["component"] for i in insts])
t0 = time.time()
m = RACSEVFusionModel().fit(insts, y, g, seed=20261221, rac_cache=ROOT / "campaign/cache/rac_features.json")
m.rac_cache = "campaign/cache/rac_features.json"
f = ROOT / "campaign/models/candidate_RAC_SEV.pkl"; f.write_bytes(pickle.dumps(m))
meta = {"candidate_RAC_SEV": {"file": f.name, "sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
        "channels": ["B5_text", "SOEG", "RAC (cross-encoder/nli-deberta-v3-base@6c749ce)", "X_execOnly"],
        "weights": m.weights, "tau_V": m.tau_V, "tau_I": m.tau_I, "soeg_family": m.soeg_family, "rac_family": m.rac_family,
        "cost_aware_mode": "Bayes action on p when (c_FA, c_FR, c_HR) are supplied"},
        "selection_evidence": ["EXP-C1-02/03: AURC -0.011 [-0.029; -0.001] vs SEV (raw p 0.044, Holm 0.18); AUC among failing oracles +0.055",
                               "EXP-C3-01: review rate 0.608 vs 0.645 under the frozen rule, bug-revealing kept 0.963 vs 0.960",
                               "EXP-C2-01: Bayes cost rule lowest development J in 3 of 4 cost profiles"],
        "frozen_at": time.strftime("%Y-%m-%d %H:%M:%S"), "seconds": round(time.time() - t0, 1)}
(ROOT / "campaign/models/FROZEN_CYCLES.json").write_text(json.dumps(meta, indent=1)); print(json.dumps(meta, indent=1))
