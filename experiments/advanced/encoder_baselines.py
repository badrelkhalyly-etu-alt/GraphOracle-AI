#!/usr/bin/env python3
"""B5 (pretrained code encoder + head) and B6 (NLI entailment verifier) — frozen protocol
campaign/preregistration/F_advanced_benchmark.md. Needs the Hugging Face Hub (notebook 09 on Colab).

  --method frozen_head : mean-pooled embeddings (UniXcoder / CodeBERT) + logistic regression trained on GO-D4J Lang
  --method finetuned   : sequence-classification fine-tuning on GO-D4J Lang (3 epochs, lr 2e-5, bs 16, len 512)
  --method nli         : zero-shot cross-encoder NLI; premise = requirement, hypothesis = verbalised assertion
Writes results/advanced_comparisons/<tag>/{e5_predictions.csv, dev_oof.csv, RUN_INFO.json}. The operating threshold
is chosen on development out-of-fold predictions only (joint risk <= 0.10), never on E5.
"""
import argparse
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "java-analyzer"), str(ROOT / "decision-engine"), str(ROOT / "experiments"),
                str(ROOT / "experiments/advanced")]
from model_registry import rev  # noqa: E402
SEED = 20261221
ENCODERS = {"unixcoder": "microsoft/unixcoder-base", "codebert": "microsoft/codebert-base"}
NLI = "cross-encoder/nli-deberta-v3-base"


def text_of(i):
    return (f"requirement: {(i.get('requirement') or '').strip()[:1500]}\n"
            f"method: {(i.get('method_source') or '').strip()[:2500]}\nassertion: {i['assert_text'].strip()}")


def verbalise(i):
    """Deterministic verbalisation of an assertion for NLI (no model involved)."""
    k, e, a = i.get("assert_kind", ""), (i.get("expected") or "").strip(), (i.get("actual") or "").strip()
    a = re.sub(r"\s+", " ", a)
    if k == "assertEquals":
        return f"{a} returns {e}."
    if k == "assertTrue":
        return f"It holds that {a or e}."
    if k == "assertFalse":
        return f"It does not hold that {a or e}."
    if k == "assertNull":
        return f"{a or e} returns null."
    if k == "assertNotNull":
        return f"{a or e} does not return null."
    return re.sub(r"\s+", " ", i["assert_text"])


def threshold_on_dev(p, y, target=0.10):
    best = 1.0
    for t in np.round(np.arange(0.50, 1.0, 0.01), 2):
        acc = np.maximum(p, 1 - p) >= t
        wrong = acc & ((p >= 0.5).astype(int) != y)
        if wrong.mean() <= target:
            return float(t)
    return best


def embed(model_id, texts, bs=16):
    import torch
    from transformers import AutoModel, AutoTokenizer
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(model_id, revision=rev(model_id))
    m = AutoModel.from_pretrained(model_id, revision=rev(model_id)).to(dev).eval()
    out = []
    with torch.no_grad():
        for s in range(0, len(texts), bs):
            b = tok(texts[s:s + bs], padding=True, truncation=True, max_length=512, return_tensors="pt").to(dev)
            h = m(**b).last_hidden_state; msk = b["attention_mask"].unsqueeze(-1)
            out.append(((h * msk).sum(1) / msk.sum(1)).cpu().numpy())
    return np.vstack(out), getattr(m.config, "_commit_hash", None) or rev(model_id)


def main():
    from run_experiments import load, dedupe, components
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import GroupKFold
    ap = argparse.ArgumentParser()
    ap.add_argument("--method", choices=["frozen_head", "finetuned", "nli"], required=True)
    ap.add_argument("--encoder", choices=list(ENCODERS), default="unixcoder")
    a = ap.parse_args()
    dev, _ = load([ROOT / "datasets/processed/lang"]); dev, _ = dedupe(dev)
    e5, _ = load([ROOT / "datasets/processed_e5" / p for p in ("cli", "csv", "codec")]); e5, _ = dedupe(e5)
    comp = components(dev)
    y = np.array([1 if i["label"] == "VALID" else 0 for i in dev]); g = np.array([comp[i["bug"]] for i in dev])
    tag = {"frozen_head": "B5_encoder_frozen_head", "finetuned": "B5_encoder_finetuned", "nli": "B6_nli"}[a.method]
    out = ROOT / "results/advanced_comparisons" / tag; out.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter(); info = {"method": a.method, "seed": SEED}
    if a.method == "frozen_head":
        Xd, mrev = embed(ENCODERS[a.encoder], [text_of(i) for i in dev])
        Xe, _ = embed(ENCODERS[a.encoder], [text_of(i) for i in e5])
        oof = np.zeros(len(y))
        for tr, te in GroupKFold(5).split(Xd, y, g):
            oof[te] = LogisticRegression(C=1.0, max_iter=2000, class_weight="balanced").fit(Xd[tr], y[tr]).predict_proba(Xd[te])[:, 1]
        pe = LogisticRegression(C=1.0, max_iter=2000, class_weight="balanced").fit(Xd, y).predict_proba(Xe)[:, 1]
        info.update({"model_id": ENCODERS[a.encoder], "revision": mrev})
    elif a.method == "finetuned":
        from finetune_head import finetune_predict  # small helper kept separate (Trainer boilerplate)
        oof, pe, mrev = finetune_predict(ENCODERS[a.encoder], [text_of(i) for i in dev], y, g,
                                        [text_of(i) for i in e5], seed=SEED)
        info.update({"model_id": ENCODERS[a.encoder], "revision": mrev, "epochs": 3, "lr": 2e-5, "batch": 16})
    else:
        from sentence_transformers import CrossEncoder
        ce = CrossEncoder(NLI, revision=rev(NLI))
        lab = [s.lower() for s in ce.model.config.id2label.values()]
        ic, ie = lab.index("contradiction"), lab.index("entailment")

        def score(xs):
            pr = ce.predict([((i.get("requirement") or "").strip()[:1500], verbalise(i)) for i in xs],
                            apply_softmax=True, batch_size=32)
            return pr[:, ie] / (pr[:, ie] + pr[:, ic] + 1e-9)
        oof, pe = score(dev), score(e5)
        info.update({"model_id": NLI, "revision": getattr(ce.model.config, "_commit_hash", None), "zero_shot": True})
    tau = threshold_on_dev(oof, y)
    conf = np.maximum(pe, 1 - pe)
    dec = np.where(conf < tau, "REVIEW", np.where(pe >= 0.5, "ACCEPT", "REJECT"))
    secs = time.perf_counter() - t0
    pd.DataFrame({"instance_id": [i["instance_id"] for i in dev], "p_valid": oof, "y": y}).to_csv(out / "dev_oof.csv", index=False)
    pd.DataFrame({"instance_id": [i["instance_id"] for i in e5], "p_valid": pe, "decision": dec,
                  "latency_ms": 1000 * secs / (len(dev) + len(e5))}).to_csv(out / "e5_predictions.csv", index=False)
    try:
        import torch
        info["gpu"] = torch.cuda.get_device_name(0) if torch.cuda.is_available() else None
    except Exception:
        pass
    info.update({"tau_dev": tau, "seconds_total": secs, "n_dev": len(dev), "n_e5": len(e5), "backend": "hf"})
    (out / "RUN_INFO.json").write_text(json.dumps(info, indent=1)); print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
