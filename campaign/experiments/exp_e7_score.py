#!/usr/bin/env python3
"""Write-once scoring of the unseen-project confirmatory corpus (Gson, Jackson-Core, Commons Compress) by every
frozen GraphOracle-AI configuration and the mutation baseline. Labels are copied for the later analysis but no metric
is computed here. Refuses to overwrite an existing prediction file."""
import json, pickle, sys, time
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / p) for p in ("java-analyzer", "decision-engine", "experiments", "campaign/experiments")]
from run_experiments import load, dedupe  # noqa: E402
from goengine import models as M  # noqa: E402
OUT = ROOT / "campaign/results/EXP-E7-00"; OUT.mkdir(parents=True, exist_ok=True)
dst = OUT / "e7_predictions.csv.gz"
assert not dst.exists(), "write-once: predictions already exist"
insts, _ = load([ROOT / "datasets/processed_e7" / p for p in ("gson", "jacksoncore", "compress")]); insts, _ = dedupe(insts)
P, LAT = {}, {}
mods = {"p_v1_B7_full": M.ProbModel.load(ROOT / "models/tier1_b7_full.pkl"),
        "p_S2_F_simplex": pickle.loads((ROOT / "campaign/models/candidate_F_simplex.pkl").read_bytes()),
        "p_S3_candidate": pickle.loads((ROOT / "campaign/models/candidate_S3_text_soeg_exec.pkl").read_bytes()),
        "p_RAC_SEV": pickle.loads((ROOT / "campaign/models/candidate_RAC_SEV.pkl").read_bytes())}
for k, m in mods.items():
    t0 = time.perf_counter()
    P[k] = m.predict_proba(insts, rac_cache=ROOT / "campaign/cache/rac_features.json") if k == "p_RAC_SEV" else m.predict_proba(insts)
    LAT[k] = 1000 * (time.perf_counter() - t0) / len(insts)
dev, _ = load([ROOT / "datasets/processed/lang"]); dev, _ = dedupe(dev)
ytr = np.array([1 if i["label"] == "VALID" else 0 for i in dev])
mut_ok = all(i.get("mutation_score") is not None for i in insts if i["exec_buggy"] == "P")
tau_mut = M.fit_b3_mutation(dev, ytr)
D = pd.DataFrame({"instance_id": [i["instance_id"] for i in insts], "project": [i["project"] for i in insts],
                  "bug": [i["bug"] for i in insts], "y": [1 if i["label"] == "VALID" else 0 for i in insts],
                  "exec_buggy": [i["exec_buggy"] for i in insts], "variant": [i["variant"] for i in insts],
                  "cell": [i.get("label_cell") for i in insts],
                  "mutation_score": [i.get("mutation_score") for i in insts],
                  "d_MUT": M.b3_mutation(insts, tau_mut), "d_COV": M.b2_coverage(insts, M.fit_b2_coverage(dev, ytr)), **P})
D.to_csv(dst, index=False)
json.dump({"n": len(D), "latency_ms": LAT, "tau_mutation_dev": tau_mut, "mutation_available_for_all_green": mut_ok,
           "rac_model": "cross-encoder/nli-deberta-v3-base@6c749ce"}, open(OUT / "scoring_info.json", "w"), indent=1, default=float)
print("written", dst, len(D))
