#!/usr/bin/env python3
"""Train the deployable Tier-1 verifier (B7_full) on all included real-bug oracles.

Inner grouped 4-fold CV over bug components provides validation predictions on which C,
Platt calibration and the abstention threshold are chosen and frozen. This model powers the API and the live
demo; reported research results come exclusively from run_experiments.py (held-out folds).
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "java-analyzer"), str(ROOT / "decision-engine"), str(ROOT / "experiments")]
from run_experiments import load, dedupe, components  # noqa: E402
from goengine.models import ProbModel  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--data", nargs="+", default=[str(ROOT / "datasets/processed/lang")])
ap.add_argument("--view", default="B7_full")
ap.add_argument("--seed", type=int, default=20261221)
args = ap.parse_args()

insts, _ = load([Path(d) for d in args.data])
insts, _ = dedupe(insts)
comp = components(insts)
y = np.array([1 if i["label"] == "VALID" else 0 for i in insts])
g = np.array([comp[i["bug"]] for i in insts])
m = ProbModel(view=args.view).fit(insts, y, g, seed=args.seed)
fit, vl = insts, []
(ROOT / "models").mkdir(exist_ok=True)
path = ROOT / f"models/tier1_{args.view.lower()}.pkl"
m.save(path)
card = {"model": path.name, "view": args.view, "C": m.C, "platt": m.platt, "tau": m.tau,
        "n_train": len(fit), "validation": "inner grouped 4-fold OOF", "oof_logloss": m.oof_logloss, "n_scalar_features": len(m.names),
        "n_text_features": len(m.tfidf.vocabulary_) if m.tfidf else 0, "fit_seconds": m.fit_seconds,
        "trained_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "note": "deployment model; evaluation numbers come from held-out folds (results/)"}
(ROOT / f"models/tier1_{args.view.lower()}.card.json").write_text(json.dumps(card, indent=1))
print(json.dumps(card))
