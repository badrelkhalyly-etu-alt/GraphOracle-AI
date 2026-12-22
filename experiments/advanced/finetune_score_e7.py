"""Score corpus II (E7) with the fine-tuned UniXcoder competitor (B5_encoder_finetuned).

The original run (notebook 11) kept no model weights, so the final model is retrained here with exactly the same
procedure as for corpus I: all 803 development oracles, seed 20261221, 3 epochs, lr 2e-5, batch 16, length 512.
The operating threshold is the development threshold already stored in RUN_INFO.json (tau_dev); nothing is fitted
or selected on corpus II.

Corpus I is predicted again by the retrained model and written to e5_recheck_predictions.csv as a reproducibility
check only; the benchmark keeps the original e5_predictions.csv.

Registered in campaign/preregistration/F_advanced_benchmark.md (amendment A3) before this script was run.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
for p in ("experiments", "experiments/advanced", "java-analyzer", "decision-engine"):
    sys.path.insert(0, str(ROOT / p))

from encoder_baselines import ENCODERS, SEED, text_of  # noqa: E402
from finetune_head import _predict, _train  # noqa: E402
from run_experiments import dedupe, load  # noqa: E402


def main():
    out = ROOT / "results/advanced_comparisons/B5_encoder_finetuned"
    info = json.loads((out / "RUN_INFO.json").read_text())
    if (out / "e7_predictions.csv").exists():
        sys.exit("e7_predictions.csv already exists: corpus II is scored once.")
    tau = float(info["tau_dev"])
    dev, _ = load([ROOT / "datasets/processed/lang"]); dev, _ = dedupe(dev)
    e5, _ = load([ROOT / "datasets/processed_e5" / p for p in ("cli", "csv", "codec")]); e5, _ = dedupe(e5)
    e7, _ = load([ROOT / "datasets/processed_e7" / p for p in ("gson", "jacksoncore", "compress")]); e7, _ = dedupe(e7)
    y = np.array([1 if i["label"] == "VALID" else 0 for i in dev])
    t0 = time.perf_counter()
    tok, m, d = _train(ENCODERS["unixcoder"], [text_of(i) for i in dev], y, SEED)
    p7 = _predict(tok, m, d, [text_of(i) for i in e7])
    p5 = _predict(tok, m, d, [text_of(i) for i in e5])
    secs = time.perf_counter() - t0

    def decide(p):
        conf = np.maximum(p, 1 - p)
        return np.where(conf < tau, "REVIEW", np.where(p >= 0.5, "ACCEPT", "REJECT"))

    pd.DataFrame({"instance_id": [i["instance_id"] for i in e7], "p_valid": p7, "decision": decide(p7),
                  "latency_ms": 1000 * secs / (len(dev) + len(e7) + len(e5))}).to_csv(out / "e7_predictions.csv", index=False)
    pd.DataFrame({"instance_id": [i["instance_id"] for i in e5], "p_valid": p5, "decision": decide(p5)}).to_csv(
        out / "e5_recheck_predictions.csv", index=False)
    orig = pd.read_csv(out / "e5_predictions.csv").set_index("instance_id").p_valid
    rc = pd.Series(p5, index=[i["instance_id"] for i in e5]).reindex(orig.index)
    import torch
    info["e7_run"] = {"retrained": True, "seconds_total": secs, "n_e7": len(e7),
                      "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
                      "torch": torch.__version__,
                      "e5_recheck_max_abs_diff": float(np.nanmax(np.abs(rc.values - orig.values))),
                      "e5_recheck_decision_agreement": float(np.mean(decide(rc.values) == decide(orig.values)))}
    (out / "RUN_INFO.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info["e7_run"], indent=1))


if __name__ == "__main__":
    main()
