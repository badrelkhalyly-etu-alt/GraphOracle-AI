#!/usr/bin/env python3
"""Freeze the S2 candidate (F_simplex late fusion, rules: fixed tau and crc-form) trained on ALL GO-D4J Lang oracles.

Selection used development data only (EXP-S1-01/02, EXP-S2-03). After this script runs, the model file and its
SHA-256 are recorded in campaign/models/FROZEN.json; external populations are evaluated with this file unchanged.
"""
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
from goengine import models as M  # noqa: E402
from fusionlib import LateFusionModel  # noqa: E402

SEED = 20261221


def main():
    insts, _ = load([ROOT / "datasets/processed/lang"])
    insts, _ = dedupe(insts)
    comp = components(insts)
    for i in insts:
        i["component"] = comp[i["bug"]]
    y = np.array([1 if i["label"] == "VALID" else 0 for i in insts])
    groups = np.array([i["component"] for i in insts])
    out = ROOT / "campaign/models"
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    meta = {}
    for name, ch in (("candidate_F_simplex", ("s", "g", "e")), ("ablation_F_simplex_noGraph", ("s", "e"))):
        m = LateFusionModel(ch).fit(insts, y, groups, seed=SEED)
        f = out / f"{name}.pkl"
        f.write_bytes(pickle.dumps(m))
        meta[name] = {"file": f.name, "sha256": hashlib.sha256(f.read_bytes()).hexdigest(), "channels": list(ch),
                      "weights": m.weights, "tau_fixed": m.tau_fixed, "tau_crc": m.tau_crc,
                      "tau_cov40_dev": m.tau_cov40_dev, "inner_n": m.inner_n,
                      "families": {c: m.models[c].family for c in ch}}
    meta.update({"frozen_at": time.strftime("%Y-%m-%d %H:%M:%S"), "seed": SEED, "train": "GO-D4J Lang, all 803 oracles",
                 "selection_evidence": ["EXP-S1-01", "EXP-S1-02", "EXP-S2-03"], "seconds": round(time.time() - t0, 1),
                 "baseline_for_comparison": "models/tier1_b7_full.pkl (frozen v1, unchanged)"})
    (out / "FROZEN.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
