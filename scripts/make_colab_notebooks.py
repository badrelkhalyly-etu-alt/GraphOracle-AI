#!/usr/bin/env python3
"""Generate the two Colab notebooks of campaign S2 (status: PREPARED, NOT EXECUTED in the build environment)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def nb(cells):
    return {"cells": [{"cell_type": t, "metadata": {}, "source": s, **({"outputs": [], "execution_count": None} if t == "code" else {})}
                      for t, s in cells],
            "metadata": {"accelerator": "GPU", "colab": {"provenance": []},
                         "kernelspec": {"display_name": "Python 3", "name": "python3"}},
            "nbformat": 4, "nbformat_minor": 5}


STATUS = ("> **Status: PREPARED — NOT EXECUTED.** Written in campaign session S2; the build environment cannot reach "
          "the Hugging Face hub. No result from this notebook is reported anywhere until it has been run and its "
          "output files committed.\n")
SETUP = '''import os, subprocess, sys
REPO_URL = os.environ.get("GRAPHORACLE_REPO_URL", "")  # or upload the repository archive to /content
if not os.path.exists("graphoracle-ai"):
    assert REPO_URL, "Set GRAPHORACLE_REPO_URL or upload graphoracle-ai/"
    subprocess.run(["git", "clone", REPO_URL, "graphoracle-ai"], check=True)
os.chdir("graphoracle-ai")
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements.txt", "transformers>=4.44", "accelerate"], check=True)
sys.path[:0] = ["java-analyzer", "decision-engine", "experiments", "campaign/experiments"]'''

enc = nb([
    ("markdown", "# 09 — Compact semantic encoder channel (EXP-COLAB-01)\n" + STATUS +
     "\nReplaces the TF-IDF semantic channel by frozen code-encoder embeddings and re-runs the S1 late-fusion protocol on "
     "**identical** partitions (seed 20261221, 3x5 grouped CV). Candidates: `microsoft/unixcoder-base` (Apache-2.0), "
     "`Salesforce/codet5p-110m-embedding` (BSD-3). Runtime: CPU ~1 h, T4 GPU ~10 min."),
    ("code", SETUP),
    ("code", '''import numpy as np, pandas as pd, torch, time
from pathlib import Path
from transformers import AutoTokenizer, AutoModel
from run_experiments import load, dedupe, components, split_groups
from goengine import models as M
from goengine.features import Evidence, text_document
from fusionlib import Fusion
SEED = 20261221
insts, _ = load([Path("datasets/processed/lang")]); insts, _ = dedupe(insts)
comp = components(insts)
for i in insts: i["component"] = comp[i["bug"]]
y = np.array([1 if i["label"] == "VALID" else 0 for i in insts]); groups = np.array([i["component"] for i in insts])
docs = [text_document(Evidence(i), with_requirement=True) + "\\n" + i.get("method_source", "")[:2000] for i in insts]'''),
    ("code", '''def embed(model_id, texts, bs=16):
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
    mdl = AutoModel.from_pretrained(model_id, trust_remote_code=True).to(dev).eval()
    out = []
    with torch.no_grad():
        for k in range(0, len(texts), bs):
            b = tok(texts[k:k + bs], padding=True, truncation=True, max_length=512, return_tensors="pt").to(dev)
            h = mdl(**b)
            if hasattr(h, "last_hidden_state"):
                m = b["attention_mask"].unsqueeze(-1)
                v = (h.last_hidden_state * m).sum(1) / m.sum(1)
            else:
                v = h  # embedding models that return the vector directly
            out.append(torch.nn.functional.normalize(v, dim=-1).cpu().numpy())
    return np.vstack(out)
EMB = {m: embed(m, docs) for m in ["microsoft/unixcoder-base", "Salesforce/codet5p-110m-embedding"]}'''),
    ("code", '''from sklearn.linear_model import LogisticRegression
rows = []
for enc_id, E in EMB.items():
    for r in range(3):
        masks = split_groups(groups, 5, np.random.default_rng(SEED + r))
        for k, te in enumerate(masks):
            tr = ~te; seed = SEED + 101 * r + k
            train = [x for x, m in zip(insts, tr) if m]; test = [x for x, m in zip(insts, te) if m]
            # inner grouped OOF for the encoder channel (same inner partition rule as ProbModel)
            ug = np.array(sorted(set(groups[tr]))); np.random.default_rng(seed).shuffle(ug)
            folds = [np.isin(groups[tr], f) for f in np.array_split(ug, 4)]
            zin = np.full(tr.sum(), np.nan)
            for vm in folds:
                clf = LogisticRegression(C=1.0, max_iter=3000).fit(E[tr][~vm], y[tr][~vm])
                zin[vm] = clf.decision_function(E[tr][vm])
            clf = LogisticRegression(C=1.0, max_iter=3000).fit(E[tr], y[tr]); zte = clf.decision_function(E[te])
            me = M.ProbModel(view="X_execOnly").fit(train, y[tr], groups[tr], seed=seed)
            mg = M.ProbModel(view="C_graphAll").fit(train, y[tr], groups[tr], seed=seed)
            def zt(mdl, d): return mdl.clf.decision_function(M._dense(mdl.family, mdl._matrix(d, fit=False)))
            for name, cols_in, cols_te in [("F_simplex_enc", [zin, mg.z_oof, me.z_oof], [zte, zt(mg, test), zt(me, test)]),
                                           ("F_simplex_enc_noGraph", [zin, me.z_oof], [zte, zt(me, test)])]:
                Zin = np.column_stack(cols_in); ok = ~np.isnan(Zin).any(1)
                f = Fusion("simplex").fit(Zin[ok], np.zeros((ok.sum(), 1)), y[tr][ok])
                p = f.predict(np.column_stack(cols_te), np.zeros((te.sum(), 1)))
                for i, pp in zip(test, p):
                    rows.append((enc_id, name, r, k, i["instance_id"], i["component"], int(i["label"] == "VALID"), pp))
out = Path("campaign/results/EXP-COLAB-01"); out.mkdir(parents=True, exist_ok=True)
pd.DataFrame(rows, columns=["encoder", "method", "repeat", "fold", "instance_id", "component", "y", "p_valid"]).to_csv(out / "predictions.csv.gz", index=False)
print("written", out)'''),
    ("markdown", "Then run `python campaign/experiments/exp_s2_matched_coverage.py`-style summaries on these predictions and commit "
                 "`campaign/results/EXP-COLAB-01/` with the notebook outputs. Until then this experiment is *prepared, not executed*."),
])

gen = nb([
    ("markdown", "# 10 — Genuine LLM test generation with open-weight models (EXP-COLAB-02)\n" + STATUS +
     "\nPre-declared protocol (do not change after seeing results): prompts = `experiments/llm_corpus/prompts.json` "
     "(Lang) and `prompts_math.json` (Math); one completion per prompt (k = 1), temperature 0.2, top-p 0.95, seed 20261221, "
     "max 1,536 new tokens. Three model families: Qwen2.5-Coder-7B-Instruct (Apache-2.0), DeepSeek-Coder-6.7B-Instruct "
     "(DeepSeek licence), IBM Granite-8B-Code-Instruct (Apache-2.0). On a T4, use the 1.5B/1.3B/3B variants and record it. "
     "Outputs follow the layout of `experiments/llm_corpus/generated*/` (raw response, extracted Java, manifest) and are "
     "executed with `experiments/llm_corpus/run_llm_corpus.py` on a machine with JDK 8 and the Defects4J checkouts."),
    ("code", SETUP),
    ("code", '''import json, re, torch
from pathlib import Path
from transformers import AutoTokenizer, AutoModelForCausalLM, set_seed
MODELS = {"qwen": "Qwen/Qwen2.5-Coder-7B-Instruct", "deepseek": "deepseek-ai/deepseek-coder-6.7b-instruct",
          "granite": "ibm-granite/granite-8b-code-instruct-4k"}
PROMPTS = json.loads(Path("experiments/llm_corpus/prompts.json").read_text()) + \\
          json.loads(Path("experiments/llm_corpus/prompts_math.json").read_text())'''),
    ("code", '''def extract_java(t):
    b = re.findall(r"```(?:java)?\\s*\\n(.*?)```", t, re.S)
    return max(b, key=len) if b else t
for fam, mid in MODELS.items():
    set_seed(20261221)
    tok = AutoTokenizer.from_pretrained(mid)
    mdl = AutoModelForCausalLM.from_pretrained(mid, torch_dtype=torch.float16, device_map="auto")
    out = Path(f"experiments/llm_corpus/generated_{fam}"); out.mkdir(parents=True, exist_ok=True)
    tests = []
    for p in PROMPTS:
        msgs = [{"role": "user", "content": p["prompt"]}]
        ids = tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt").to(mdl.device)
        gen = mdl.generate(ids, max_new_tokens=1536, do_sample=True, temperature=0.2, top_p=0.95)
        raw = tok.decode(gen[0, ids.shape[1]:], skip_special_tokens=True)
        cls = p["class"] + "LLMTest"
        code = re.sub(r"public\\s+class\\s+\\w+", f"public class {cls}", extract_java(raw), count=1)
        if not code.lstrip().startswith("package"):
            code = f"package {p['package']};\\n\\n" + code
        d = out / p["bug"]; d.mkdir(exist_ok=True)
        (d / f"{cls}.java").write_text(code); (d / f"{cls}.raw.txt").write_text(raw)
        tests.append({"bug": p["bug"], "package": p["package"], "class": cls, "file": f"{p['bug']}/{cls}.java"})
    (out / "manifest.json").write_text(json.dumps({"generator": f"{mid}, k=1, T=0.2, top_p=0.95, seed 20261221",
        "protocol": "prompts.json + prompts_math.json; buggy focal method + Javadoc only", "tests": tests}, indent=1))
    del mdl; torch.cuda.empty_cache()'''),
])

for name, n in (("09_semantic_encoder_colab.ipynb", enc), ("10_open_weight_llm_generation_colab.ipynb", gen)):
    (ROOT / "notebooks" / name).write_text(json.dumps(n, indent=1))
    print("written", name)
