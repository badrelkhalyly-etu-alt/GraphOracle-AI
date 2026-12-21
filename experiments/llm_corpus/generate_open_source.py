#!/usr/bin/env python3
"""Replicate the LLM-generated test corpus (E3) with a local open-source model.

Uses the exact prompts of prompts.json (buggy focal method + Javadoc only; no fixed code,
developer test, bug report or label) and a local Ollama server (https://ollama.com), e.g.

    ollama pull qwen2.5-coder:7b
    python experiments/llm_corpus/generate_open_source.py --model qwen2.5-coder:7b --out experiments/llm_corpus/generated_qwen

then evaluate the new directory exactly like the original corpus:

    python experiments/llm_corpus/run_llm_corpus.py --generated experiments/llm_corpus/generated_qwen

One completion per prompt, fixed seed and temperature, so runs are repeatable for a given model build.
The generated classes are never used for training, model selection or calibration.
"""
import argparse
import datetime
import json
import re
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent


def generate(host: str, model: str, prompt: str, seed: int, temperature: float) -> str:
    body = json.dumps({"model": model, "prompt": prompt, "stream": False,
                       "options": {"seed": seed, "temperature": temperature}}).encode()
    req = urllib.request.Request(f"{host}/api/generate", data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read())["response"]


def extract_java(text: str) -> str:
    blocks = re.findall(r"```(?:java)?\s*\n(.*?)```", text, flags=re.S)
    return max(blocks, key=len) if blocks else text


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--host", default="http://localhost:11434")
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=20261221)
    ap.add_argument("--temperature", type=float, default=0.2)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    prompts = json.loads((HERE / "prompts.json").read_text())
    tests = []
    for p in prompts:
        raw = generate(a.host, a.model, p["prompt"], a.seed, a.temperature)
        code = extract_java(raw)
        cls = f'{p["class"]}LLMTest'
        code = re.sub(r"public\s+class\s+\w+", f"public class {cls}", code, count=1)
        if not code.lstrip().startswith("package"):
            code = f'package {p["package"]};\n\n' + code
        d = out / p["bug"]
        d.mkdir(exist_ok=True)
        (d / f"{cls}.java").write_text(code)
        (d / f"{cls}.raw.txt").write_text(raw)
        tests.append({"bug": p["bug"], "package": p["package"], "class": cls, "file": f'{p["bug"]}/{cls}.java'})
        print(p["bug"], cls)
    (out / "manifest.json").write_text(json.dumps({
        "generator": f"{a.model} via Ollama, seed {a.seed}, temperature {a.temperature}, one completion per prompt",
        "protocol": "prompts.json; buggy focal method + Javadoc only; no fixed code, developer tests, bug report or labels",
        "generated_at": datetime.date.today().isoformat(), "tests": tests}, indent=1))


if __name__ == "__main__":
    main()
