#!/usr/bin/env python3
"""Score an additional population with an already-run competitor, without refitting anything on it.

  python experiments/advanced/score_population.py --tag B6_nli --population e7
B5 frozen head: the logistic head is refitted on the development embeddings exactly as in the original run (same data,
same hyper-parameters) and applied to the new population; B6: zero-shot; B7: same model, prompt and c* as recorded
in RUN_INFO.json. The development-selected threshold of each competitor is reused. Writes <population>_predictions.csv
(no label column).
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "java-analyzer"), str(ROOT / "decision-engine"), str(ROOT / "experiments"),
                str(ROOT / "experiments/advanced")]
POPS = {"e7": ["datasets/processed_e7/gson", "datasets/processed_e7/jacksoncore", "datasets/processed_e7/compress"]}

ap = argparse.ArgumentParser()
ap.add_argument("--tag", required=True)
ap.add_argument("--population", required=True, choices=list(POPS))
a = ap.parse_args()
from run_experiments import load, dedupe  # noqa: E402
out = ROOT / "results/advanced_comparisons" / a.tag
ri = json.loads((out / "RUN_INFO.json").read_text())
assert ri.get("backend") == "hf" and not ri.get("limited_debug_run"), "competitor run not valid"
insts, _ = load([ROOT / p for p in POPS[a.population]]); insts, _ = dedupe(insts)
ids = [i["instance_id"] for i in insts]
t0 = time.perf_counter()
if a.tag == "B5_encoder_frozen_head":
    import encoder_baselines as EB
    from sklearn.linear_model import LogisticRegression
    dev, _ = load([ROOT / "datasets/processed/lang"]); dev, _ = dedupe(dev)
    y = np.array([1 if i["label"] == "VALID" else 0 for i in dev])
    Xd, _ = EB.embed(EB.ENCODERS["unixcoder"], [EB.text_of(i) for i in dev])
    Xp, _ = EB.embed(EB.ENCODERS["unixcoder"], [EB.text_of(i) for i in insts])
    p = LogisticRegression(C=1.0, max_iter=2000, class_weight="balanced").fit(Xd, y).predict_proba(Xp)[:, 1]
    tau = ri["tau_dev"]; conf = np.maximum(p, 1 - p)
    dec = np.where(conf < tau, "REVIEW", np.where(p >= .5, "ACCEPT", "REJECT")); n_eff = len(dev) + len(insts)
elif a.tag == "B6_nli":
    import encoder_baselines as EB
    from sentence_transformers import CrossEncoder
    from model_registry import rev
    ce = CrossEncoder(EB.NLI, revision=rev(EB.NLI))
    lab = [s.lower() for s in ce.model.config.id2label.values()]; ic, ie = lab.index("contradiction"), lab.index("entailment")
    pr = ce.predict([((i.get("requirement") or "").strip()[:1500], EB.verbalise(i)) for i in insts], apply_softmax=True, batch_size=32)
    p = pr[:, ie] / (pr[:, ie] + pr[:, ic] + 1e-9)
    tau = ri["tau_dev"]; conf = np.maximum(p, 1 - p)
    dec = np.where(conf < tau, "REVIEW", np.where(p >= .5, "ACCEPT", "REJECT")); n_eff = len(insts)
elif a.tag.startswith("B7_judge_"):
    import llm_judge as J
    fam = a.tag.replace("B7_judge_", "")
    be = J.GGUFBackend(*J.GGUF[fam]) if fam in J.GGUF else J.HFBackend(J.MODELS[fam])
    E = J.run(insts, be, out, a.population)
    p = E.p_valid.values
    dec = np.array([J.decision(v, c, ri["c_star_dev"]) for v, c in zip(E.verdict, E.confidence)])
    pd.DataFrame({"instance_id": E.instance_id, "verdict": E.verdict, "confidence": E.confidence, "p_valid": p,
                  "decision": dec, "latency_ms": E.latency_ms}).to_csv(out / f"{a.population}_predictions.csv", index=False)
    print("written", out / f"{a.population}_predictions.csv"); sys.exit(0)
else:
    sys.exit("unsupported tag")
secs = time.perf_counter() - t0
pd.DataFrame({"instance_id": ids, "p_valid": p, "decision": dec, "latency_ms": 1000 * secs / n_eff}).to_csv(
    out / f"{a.population}_predictions.csv", index=False)
print("written", out / f"{a.population}_predictions.csv", len(ids))
