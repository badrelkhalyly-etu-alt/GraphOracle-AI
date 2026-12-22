#!/usr/bin/env python3
"""B7 — open-weight LLM-as-a-Judge for oracle verification (frozen protocol:
campaign/preregistration/F_advanced_benchmark.md, section 2).

Runs on a machine that can reach the Hugging Face Hub (notebook 11, Colab GPU). Outputs, per model:
  results/advanced_comparisons/B7_judge_<family>/{raw_responses.jsonl, e5_predictions.csv, dev_predictions.csv,
  RUN_INFO.json}
Raw responses are written before parsing; unparsable responses are never repaired (verdict UNPARSABLE -> REVIEW).
`--backend mock` exists only to test the parsing and bookkeeping code; its outputs go to a separate folder named
MOCK_NOT_A_RESULT and are refused by the evaluation harness.
"""
import argparse
import hashlib
import os
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "java-analyzer"), str(ROOT / "decision-engine"), str(ROOT / "experiments")]
PROMPT = (ROOT / "experiments/advanced/judge_prompt.txt").read_text()
sys.path.insert(0, str(ROOT / "experiments/advanced"))
from model_registry import rev  # noqa: E402
MODELS = {"qwen": "Qwen/Qwen2.5-Coder-7B-Instruct", "deepseek": "deepseek-ai/deepseek-coder-6.7b-instruct",
          "granite": "ibm-granite/granite-8b-code-instruct-4k",
          "qwen_small_cpu": "Qwen/Qwen2.5-Coder-1.5B-Instruct"}   # amendment A2: run through the official GGUF build
GGUF = {"qwen_small_cpu": ("Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF", "qwen2.5-coder-1.5b-instruct-q8_0.gguf",
                           "f86cb2c1fa58255f8052cc32aeede1b7482d4361")}
GEN = {"do_sample": False, "max_new_tokens": 256}
OUTCOME = {"P": "the assertion passes", "F": "the assertion fails", "E": "an exception is raised"}
JSON_RE = re.compile(r"\{[^{}]*\}", re.S)


def build_prompt(i):
    return PROMPT.format(requirement=(i.get("requirement") or "(no documentation)").strip()[:3000],
                         method_source=(i.get("method_source") or "").strip()[:6000],
                         assert_text=i["assert_text"].strip(),
                         exec_outcome=OUTCOME.get(i.get("exec_buggy"), "unknown"))


def parse(text):
    """Strict parser: the first JSON object with a legal verdict and a numeric confidence in [0, 1]."""
    for m in JSON_RE.finditer(text or ""):
        try:
            o = json.loads(m.group(0))
        except json.JSONDecodeError:
            continue
        v = str(o.get("verdict", "")).upper()
        c = o.get("confidence")
        if v in ("VALID", "INVALID", "UNSURE") and isinstance(c, (int, float)) and 0 <= c <= 1:
            return v, float(c)
    return "UNPARSABLE", np.nan


def p_valid(v, c):
    return {"VALID": c, "INVALID": 1 - c}.get(v, 0.5)


def decision(v, c, cstar):
    if v == "VALID" and c >= cstar:
        return "ACCEPT"
    if v == "INVALID" and c >= cstar:
        return "REJECT"
    return "REVIEW"


class HFBackend:
    def __init__(self, model_id, cpu=False):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        self.tok = AutoTokenizer.from_pretrained(model_id, revision=rev(model_id))
        if cpu:
            torch.manual_seed(20261221)
            self.model = AutoModelForCausalLM.from_pretrained(model_id, revision=rev(model_id), torch_dtype=torch.float32)
        else:
            from transformers import BitsAndBytesConfig
            q = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16)
            self.model = AutoModelForCausalLM.from_pretrained(model_id, revision=rev(model_id), quantization_config=q, device_map="auto")
        self.model.eval(); self.torch = torch
        self.revision = getattr(self.model.config, "_commit_hash", None) or rev(model_id)

    def __call__(self, prompt):
        msgs = [{"role": "user", "content": prompt}]
        ids = self.tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt").to(self.model.device)
        with self.torch.no_grad():
            out = self.model.generate(ids, pad_token_id=self.tok.eos_token_id, **GEN)
        return self.tok.decode(out[0, ids.shape[1]:], skip_special_tokens=True)


class GGUFBackend:
    """llama.cpp inference of an official GGUF build (amendment A2): greedy, same prompt and chat template."""
    def __init__(self, repo, fname, revision, threads=2):
        from huggingface_hub import hf_hub_download
        from llama_cpp import Llama
        path = hf_hub_download(repo, fname, revision=revision)
        self.llm = Llama(model_path=path, n_ctx=4096, n_threads=threads, seed=20261221, verbose=False)
        self.revision = f"{repo}@{revision}/{fname}"

    def __call__(self, prompt):
        out = self.llm.create_chat_completion(messages=[{"role": "user", "content": prompt}], temperature=0.0,
                                              top_p=1.0, top_k=1, max_tokens=GEN["max_new_tokens"], seed=20261221)
        return out["choices"][0]["message"]["content"]


class MockBackend:
    """Deterministic fake used ONLY for unit tests of the bookkeeping; never a result."""
    revision = "mock"

    def __call__(self, prompt):
        h = int(hashlib.sha1(prompt.encode()).hexdigest(), 16)
        return ['{"verdict": "VALID", "confidence": 0.9, "reason": "mock"}', "I think it is valid.",
                '{"verdict": "INVALID", "confidence": 0.7, "reason": "mock"}'][h % 3]


def run(insts, backend, out, tag):
    """Checkpointed: responses already in raw_responses_<tag>.jsonl are reused (interruption recovery); the
    file is append-only, so a response is generated once and never replaced."""
    out.mkdir(parents=True, exist_ok=True)
    rows, done = [], {}
    rf = out / f"raw_responses_{tag}.jsonl"
    if rf.exists():
        for line in rf.read_text().splitlines():
            if line.strip():
                o = json.loads(line); done[o["instance_id"]] = o
    with open(rf, "a") as raw:
        for i in insts:
            if i["instance_id"] in done:
                o = done[i["instance_id"]]; v, c = parse(o["response"])
                rows.append({"instance_id": i["instance_id"], "verdict": v, "confidence": c, "p_valid": p_valid(v, c),
                             "latency_ms": o["latency_ms"], "y": 1 if i["label"] == "VALID" else 0})
                continue
            pr = build_prompt(i)
            t0 = time.perf_counter(); txt = backend(pr); dt = 1000 * (time.perf_counter() - t0)
            raw.write(json.dumps({"instance_id": i["instance_id"], "prompt_sha1": hashlib.sha1(pr.encode()).hexdigest(),
                                  "response": txt, "latency_ms": dt}) + "\n"); raw.flush()
            v, c = parse(txt)
            rows.append({"instance_id": i["instance_id"], "verdict": v, "confidence": c,
                         "p_valid": p_valid(v, c), "latency_ms": dt, "y": 1 if i["label"] == "VALID" else 0})
    return pd.DataFrame(rows)


def select_cstar(dev, target=0.10):
    """Smallest confidence threshold whose joint risk on development data is <= target (protocol section 3)."""
    for c in np.round(np.arange(0.50, 1.001, 0.05), 2):
        d = dev.apply(lambda r: decision(r.verdict, r.confidence, c), axis=1)
        wrong = ((d == "ACCEPT") & (dev.y == 0)) | ((d == "REJECT") & (dev.y == 1))
        if wrong.mean() <= target:
            return float(c)
    return 1.01  # never decide automatically


def main():
    from run_experiments import load, dedupe
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", choices=list(MODELS), required=True)
    ap.add_argument("--backend", choices=["hf", "mock"], default="hf")
    ap.add_argument("--limit", type=int, default=0, help="debug only; a limited run is never reported")
    a = ap.parse_args()
    if a.backend == "mock":
        out = ROOT / "results/advanced_comparisons/MOCK_NOT_A_RESULT" / a.family
        be = MockBackend()
    else:
        out = ROOT / f"results/advanced_comparisons/B7_judge_{a.family}"
        be = (GGUFBackend(*GGUF[a.family], threads=int(os.environ.get("GO_THREADS", "2"))) if a.family in GGUF
              else HFBackend(MODELS[a.family], cpu=a.family.endswith("_cpu")))
    dev, _ = load([ROOT / "datasets/processed/lang"]); dev, _ = dedupe(dev)
    e5, _ = load([ROOT / "datasets/processed_e5" / p for p in ("cli", "csv", "codec")]); e5, _ = dedupe(e5)
    if a.limit:
        dev, e5 = dev[:a.limit], e5[:a.limit]
    elif a.family.endswith("_cpu"):   # amendment A1: c* selected on a fixed stratified dev subsample of 200
        rng = np.random.default_rng(20261221)
        yy = np.array([i["label"] == "VALID" for i in dev])
        pick = np.concatenate([rng.choice(np.where(yy == v)[0], round(200 * (yy == v).mean()), replace=False) for v in (True, False)])
        dev = [dev[k] for k in sorted(pick)]
    D = run(dev, be, out, "dev"); D.to_csv(out / "dev_predictions.csv", index=False)
    cstar = select_cstar(D)
    E = run(e5, be, out, "e5")
    E["decision"] = [decision(v, c, cstar) for v, c in zip(E.verdict, E.confidence)]
    E.drop(columns="y").to_csv(out / "e5_predictions.csv", index=False)
    info = {"model_id": MODELS[a.family], "revision": be.revision, "generation": GEN, "c_star_dev": cstar,
            "unparsable_dev": int((D.verdict == "UNPARSABLE").sum()), "unparsable_e5": int((E.verdict == "UNPARSABLE").sum()),
            "n_dev": len(D), "n_e5": len(E), "limited_debug_run": bool(a.limit), "backend": a.backend,
            "cpu_amendment": "A2 (GGUF q8_0, llama.cpp)" if a.family in GGUF else None}
    try:
        import torch
        info["gpu"] = torch.cuda.get_device_name(0) if torch.cuda.is_available() else None
    except Exception:
        pass
    (out / "RUN_INFO.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
