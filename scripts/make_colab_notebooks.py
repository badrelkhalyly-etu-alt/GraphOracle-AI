#!/usr/bin/env python3
"""Generate the three GPU notebooks (09, 10, 11) for Google Colab Pro.

Shared features: repository initialisation from GitHub (URL + revision) or from an uploaded graphoracle-ai.zip;
pinned packages and model revisions (experiments/advanced/model_registry.py); GPU detection and memory cleanup;
checkpoints mirrored to Google Drive (interruption recovery); one results archive per notebook with a sha256 manifest.
Status of all three in the build environment: PREPARED, NOT EXECUTED (Hugging Face CDN unreachable, no GPU)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def nb(cells):
    return {"cells": [{"cell_type": t, "metadata": {}, "source": s,
                       **({"outputs": [], "execution_count": None} if t == "code" else {})} for t, s in cells],
            "metadata": {"accelerator": "GPU", "colab": {"provenance": [], "gpuType": "L4"},
                         "kernelspec": {"display_name": "Python 3", "name": "python3"}},
            "nbformat": 4, "nbformat_minor": 5}


STATUS = ("> **Execution status: PREPARED — NOT EXECUTED.** No number from this notebook is reported anywhere until it "
          "has run on a machine with GPU and Hugging Face access and its results archive has been imported "
          "(`scripts/import_colab_results.py`). Its `RUN_INFO.json` files then record GPU, packages and model revisions.\n")

STATUS_09 = ("> **Execution status: EXECUTED** on Google Colab, Tesla T4, 2026-12-22 (torch 2.5.1, transformers 4.46.3, "
             "code at commit 14b9fe4). The results archive was imported with `scripts/import_colab_results.py` (checksums "
             "verified) into `campaign/results/EXP-COLAB-01/`, including `RUN_INFO.json`. This copy has no stored outputs.\n")

STATUS_10 = '> **Execution status: EXECUTED** on Google Colab Pro, NVIDIA L4 (22 GB), 2026-12-22 (torch 2.5.1, transformers 4.46.3, code at commit 14b9fe4). Generated classes, execution labels and RUN_INFO.json were imported with verified checksums into `experiments/llm_corpus/generated_*` and `results/genuine_llm_generation/`; the pooled analysis is `campaign/results/EXP-E6-CONF/`.\n'
STATUS_11 = '> **Execution status: EXECUTED** on Google Colab Pro, NVIDIA A100-SXM4 (80 GB), 2026-12-22 (torch 2.5.1, transformers 4.46.3, code at commit 14b9fe4). Results were imported with verified checksums into `results/advanced_comparisons/`. The fine-tuned encoder was scored on the first cross-project benchmark only (see amendments A3/A3b).\n'

PARAMS = '''# ---- parameters (edit only these) -------------------------------------------------------------
GRAPHORACLE_REPO_URL = "https://github.com/badrelkhalyly-etu-alt/GraphOracle-AI.git"   # "" -> use an uploaded ZIP instead
GRAPHORACLE_REVISION = "14b9fe4cfe80e91fa8a8bcb5d8be85785ac98168"   # published commit of the frozen repository
USE_DRIVE_CHECKPOINTS = True       # mirror checkpoints to Google Drive so an interrupted session can resume
'''

SETUP = '''import os, sys, subprocess, json, platform, datetime, shutil, importlib
from pathlib import Path
IN_COLAB = "google.colab" in sys.modules
BASE = Path("/content") if IN_COLAB else Path.cwd().parent
REPO = BASE / "graphoracle-ai"
if Path.cwd().name == "notebooks" and Path("../campaign").exists():
    REPO = Path.cwd().parent                                        # local clone
elif not REPO.exists():
    if (BASE / "graphoracle-ai.zip").exists():                      # 1) uploaded archive (git archive, prefix graphoracle-ai/)
        subprocess.run(["unzip", "-q", str(BASE / "graphoracle-ai.zip"), "-d", str(BASE)], check=True)
    elif GRAPHORACLE_REPO_URL:                                      # 2) GitHub at a fixed revision
        subprocess.run(["git", "clone", "-q", GRAPHORACLE_REPO_URL, str(REPO)], check=True)
        subprocess.run(["git", "-C", str(REPO), "checkout", "-q", GRAPHORACLE_REVISION], check=True)
    else:
        raise SystemExit("Upload graphoracle-ai.zip to /content (Files panel) or set GRAPHORACLE_REPO_URL.")
os.chdir(REPO)
sys.path[:0] = [str(REPO / p) for p in ("java-analyzer", "decision-engine", "experiments", "experiments/advanced",
                                         "campaign/experiments")]
# ---- pinned packages; torch is pinned too because transformers 4.46.3 is validated with torch 2.5.1
PINS = ["transformers==4.46.3", "accelerate==1.1.1", "bitsandbytes==0.44.1", "sentence-transformers==3.3.1"]
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements.txt"] + PINS, check=True)
import torch
import importlib.util
_restart = False
if not torch.__version__.startswith("2.5.1"):
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "torch==2.5.1"], check=True); _restart = True
if importlib.util.find_spec("torchvision") or importlib.util.find_spec("torchaudio"):
    # Colab's torchvision/torchaudio are built for Colab's own torch and break transformers under torch 2.5.1
    # ("torchvision::nms does not exist"); the text models used here do not need them.
    subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", "-q", "torchvision", "torchaudio"], check=True); _restart = True
if _restart:
    print("torch 2.5.1 set up -> the runtime restarts now; run all cells again (nothing is lost).")
    os.kill(os.getpid(), 9)
# ---- GPU detection
GPU = torch.cuda.get_device_name(0) if torch.cuda.is_available() else None
VRAM_GB = torch.cuda.get_device_properties(0).total_memory / 2**30 if GPU else 0.0
from model_registry import REVISIONS
RUN_INFO = {"executed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(), "python": platform.python_version(),
            "torch": torch.__version__, "transformers": importlib.import_module("transformers").__version__,
            "gpu": GPU, "vram_gb": round(VRAM_GB, 1), "repo_revision": GRAPHORACLE_REVISION, "model_revisions": REVISIONS}
print(json.dumps(RUN_INFO, indent=1))
assert GPU, "No GPU: Runtime > Change runtime type > GPU (T4 for 09/11-B5/B6, L4 or A100 for 10 and 11-B7)."
# ---- checkpoints mirrored to Google Drive
CKPT = None
if IN_COLAB and USE_DRIVE_CHECKPOINTS:
    from google.colab import drive
    drive.mount("/content/drive")
    CKPT = Path("/content/drive/MyDrive/graphoracle_ckpt"); CKPT.mkdir(parents=True, exist_ok=True)
def restore(rel):
    """Copy a checkpointed folder from Drive back into the repository (interruption recovery)."""
    if CKPT and (CKPT / rel).exists():
        shutil.copytree(CKPT / rel, REPO / rel, dirs_exist_ok=True); print("restored", rel)
def persist(rel):
    if CKPT and (REPO / rel).exists():
        shutil.copytree(REPO / rel, CKPT / rel, dirs_exist_ok=True)
def free_gpu():
    import gc; gc.collect(); torch.cuda.empty_cache()'''


def export_cell(name, paths):
    return f'''# ---- one downloadable results archive for this notebook (sha256 manifest; importable with scripts/import_colab_results.py)
r = subprocess.run([sys.executable, "scripts/export_colab_results.py", "--name", "{name}", "--paths"] + {paths!r},
                   capture_output=True, text=True, check=True)
print(r.stdout)
ZIP = r.stdout.strip().split()[0]
if CKPT: shutil.copy2(ZIP, CKPT / Path(ZIP).name)
if IN_COLAB:
    from google.colab import files; files.download(ZIP)'''


# ============================== 09 ==========================================================================
n09 = nb([
    ("markdown", "# 09 — Semantic encoder channel (development corpus)\n" + STATUS_09 +
     "\n**Objective.** On GO-D4J (803 oracles, identical 3×5 grouped partitions, seed 20261221) compare the semantic "
     "channels A TF-IDF (stored), B frozen code-encoder embeddings (UniXcoder, CodeT5+-110M-embedding), C trained "
     "classification head (in notebook 11, B5), D NLI entailment probes (DeBERTa-v3-small), E late fusion of B/D with "
     "execution. Exploratory: development data only; nothing here touches E5 labels.\n\n"
     "**Hardware.** T4 (16 GB) is enough; ≈ 15 min. **Outputs.** `campaign/results/EXP-COLAB-01/` → archive "
     "`colab_09_semantic_encoder_<UTC>.zip`."),
    ("code", PARAMS), ("code", SETUP),
    ("code", '''restore("campaign/results/EXP-COLAB-01")
import numpy as np, pandas as pd
from transformers import AutoTokenizer, AutoModel
from run_experiments import load, dedupe, components, split_groups
from goengine import models as M
from goengine.features import Evidence, text_document
from fusionlib import Fusion
SEED = 20261221
OUT = REPO / "campaign/results/EXP-COLAB-01"; OUT.mkdir(parents=True, exist_ok=True)
insts, _ = load([Path("datasets/processed/lang")]); insts, _ = dedupe(insts)
comp = components(insts)
for i in insts: i["component"] = comp[i["bug"]]
y = np.array([1 if i["label"] == "VALID" else 0 for i in insts]); groups = np.array([i["component"] for i in insts])
docs = [text_document(Evidence(i), with_requirement=True) + "\\n" + i.get("method_source", "")[:2000] for i in insts]
print(len(insts), "oracles")'''),
    ("code", '''def embed(model_id, texts, bs=16):
    """Mean-pooled, L2-normalised embeddings; cached on disk (checkpoint)."""
    f = OUT / f"emb_{model_id.replace('/', '__')}_{abs(hash(tuple(texts))) % 10**8}.npy"
    if f.exists(): return np.load(f)
    tok = AutoTokenizer.from_pretrained(model_id, revision=REVISIONS[model_id], trust_remote_code=True)
    mdl = AutoModel.from_pretrained(model_id, revision=REVISIONS[model_id], trust_remote_code=True).to("cuda").eval()
    out = []
    with torch.no_grad():
        for k in range(0, len(texts), bs):
            b = tok(texts[k:k + bs], padding=True, truncation=True, max_length=512, return_tensors="pt").to("cuda")
            h = mdl(**b)
            if hasattr(h, "last_hidden_state"):
                m = b["attention_mask"].unsqueeze(-1); v = (h.last_hidden_state * m).sum(1) / m.sum(1)
            else:
                v = h
            out.append(torch.nn.functional.normalize(v, dim=-1).cpu().numpy())
    del mdl; free_gpu()
    E = np.vstack(out); np.save(f, E); persist("campaign/results/EXP-COLAB-01"); return E
EMB = {m: embed(m, docs) for m in ["microsoft/unixcoder-base", "Salesforce/codet5p-110m-embedding"]}'''),
    ("code", '''from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
def zt(mdl, d): return mdl.clf.decision_function(M._dense(mdl.family, mdl._matrix(d, fit=False)))
def inner_folds(groups_tr, seed):
    ug = np.array(sorted(set(groups_tr))); np.random.default_rng(seed).shuffle(ug)
    return [np.isin(groups_tr, f) for f in np.array_split(ug, 4)]
def channel(X, tr, te, seed, scale=False):
    mk = (lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))) if scale else (lambda: LogisticRegression(C=1.0, max_iter=3000))
    zin = np.full(tr.sum(), np.nan)
    for vm in inner_folds(groups[tr], seed):
        zin[vm] = mk().fit(X[tr][~vm], y[tr][~vm]).decision_function(X[tr][vm])
    return zin, mk().fit(X[tr], y[tr]).decision_function(X[te])'''),
    ("code", '''import re
from sentence_transformers import CrossEncoder
NLI_ID = "cross-encoder/nli-deberta-v3-small"
pf = OUT / "semantic_probe_features.npy"
if pf.exists():
    PROBE = np.load(pf)
else:
    nli = CrossEncoder(NLI_ID, revision=REVISIONS[NLI_ID], device="cuda")
    lab = [s.lower() for s in nli.model.config.id2label.values()]; ic, ie = lab.index("contradiction"), lab.index("entailment")
    def verbalise(i):
        k, e, a = i["assert_kind"], i.get("expected", ""), i.get("actual", "")
        return {"assertTrue": f"{a} is true", "assertFalse": f"{a} is false", "assertNull": f"{a} returns null",
                "assertNotNull": f"{a} does not return null"}.get(k, f"{a} returns {e}")
    def sentences(req):
        s = [x.strip() for x in re.split(r"(?<=[.!?])\\s+|\\n\\s*\\n", re.sub(r"<[^>]+>", " ", req or "")) if len(x.strip()) > 12]
        return s[:20] or ["no documentation"]
    code_emb = embed("microsoft/unixcoder-base", [i.get("method_source", "")[:2000] for i in insts])
    req_emb = embed("microsoft/unixcoder-base", [i.get("requirement", "")[:2000] or "none" for i in insts])
    as_emb = embed("microsoft/unixcoder-base", [i["assert_text"] for i in insts])
    probe = []
    for n, i in enumerate(insts):
        ss = sentences(i.get("requirement", ""))
        pr = nli.predict([(s, verbalise(i)) for s in ss], apply_softmax=True)
        probe.append([pr[:, ie].max(), pr[:, ic].max(), pr[:, ie].mean(), pr[:, ic].mean(),
                      float(req_emb[n] @ as_emb[n]), float(code_emb[n] @ as_emb[n]), float(req_emb[n] @ code_emb[n]), float(len(ss))])
    PROBE = np.array(probe); np.save(pf, PROBE); del nli; free_gpu(); persist("campaign/results/EXP-COLAB-01")
print(PROBE.shape)'''),
    ("code", '''rows = []
for r in range(3):
    for k, te in enumerate(split_groups(groups, 5, np.random.default_rng(SEED + r))):
        tr = ~te; seed = SEED + 101 * r + k
        train = [x for x, m in zip(insts, tr) if m]; test = [x for x, m in zip(insts, te) if m]
        me = M.ProbModel(view="X_execOnly").fit(train, y[tr], groups[tr], seed=seed)
        zi_e, zt_e = me.z_oof, zt(me, test)
        chans = {f"B_frozen_{m.split('/')[1]}": channel(E, tr, te, seed) for m, E in EMB.items()}
        chans["D_nli_probes"] = channel(PROBE, tr, te, seed, scale=True)
        for name, (zi, zo) in chans.items():
            rows += [(name + "_alone", r, k, i["instance_id"], int(i["label"] == "VALID"), 1 / (1 + np.exp(-z))) for i, z in zip(test, zo)]
            Zi = np.column_stack([zi, zi_e]); ok = ~np.isnan(Zi).any(1)
            f = Fusion("simplex").fit(Zi[ok], np.zeros((ok.sum(), 1)), y[tr][ok])
            p = f.predict(np.column_stack([zo, zt_e]), np.zeros((te.sum(), 1)))
            rows += [("E_fusion_" + name + "+exec", r, k, i["instance_id"], int(i["label"] == "VALID"), pp) for i, pp in zip(test, p)]
P = pd.DataFrame(rows, columns=["method", "repeat", "fold", "instance_id", "y", "p_valid"])
P.to_csv(OUT / "predictions.csv.gz", index=False)
def aurc(p, yy):
    conf = np.maximum(p, 1 - p); o = np.argsort(-conf, kind="stable"); err = ((p[o] >= .5) != yy[o]).astype(float)
    return float(np.mean(np.cumsum(err) / np.arange(1, len(err) + 1)))
S = P.groupby(["method", "repeat"]).apply(lambda g: pd.Series({"AURC": aurc(g.p_valid.values, g.y.values),
        "brier": float(np.mean((g.p_valid - g.y) ** 2))})).groupby("method").agg(["mean", "std"])
S.to_csv(OUT / "summary.csv"); print(S.round(3))
print("Reference (stored, same partitions): A TF-IDF text+exec AURC 0.149; SEV text+SOEG+exec 0.146 (EXP-S3-01).")
(OUT / "RUN_INFO.json").write_text(json.dumps({**RUN_INFO, "backend": "hf", "notebook": "09"}, indent=1))
persist("campaign/results/EXP-COLAB-01")'''),
    ("code", export_cell("colab_09_semantic_encoder", ["campaign/results/EXP-COLAB-01"])),
])

# ============================== 10 ==========================================================================
n10 = nb([
    ("markdown", "# 10 — E6: genuine test generation with open-weight models and differential execution\n" + STATUS_10 +
     "\n**Pre-registered budget** (`campaign/preregistration/E6_llm_generation.md`, erratum included): "
     "**102 prompts** (Lang 30, Math 17, CLI 30, CSV 12, Codec 13) × **3 model families** × **k = 1** = "
     "**306 generated test classes**. Temperature 0.2, top-p 0.95, seed 20261221, ≤ 1,536 new tokens, fp16. "
     "No resampling, no repair, no selection: every completion is kept, compiled and executed, and every exclusion is "
     "logged with its reason.\n\n**Populations.** E6-dev = Lang, Math; E6-conf = CLI, CSV, Codec. E6-conf shares 19 of "
     "55 bugs and 7 focal methods with E5: it is reported separately for the 36 non-overlapping and the 19 overlapping "
     "bugs and is **not** an unseen-project validation. Genuine invalid oracles are never pooled with constructed ones.\n\n"
     "**Hardware.** GPU with ≥ 22 GB (L4 or A100); ≈ 2–3 h generation, ≈ 2 h execution (CPU). Toolchain (JDK 8, "
     "Defects4J metadata, Commons repositories, JaCoCo) is installed from GitHub by `scripts/setup_toolchain.sh`.\n\n"
     "**Outputs.** `experiments/llm_corpus/generated_{qwen,deepseek,granite}/` (raw responses, Java classes, manifest), "
     "`results/genuine_llm_generation/` (per-bug execution records, logs, analysis) → archive `colab_10_e6_<UTC>.zip`."),
    ("code", PARAMS), ("code", SETUP),
    ("code", '''assert VRAM_GB >= 22, f"E6 needs >= 22 GB VRAM for fp16 7-8B models (found {VRAM_GB:.0f} GB on {GPU}); use L4 or A100."
import re
from transformers import AutoTokenizer, AutoModelForCausalLM, set_seed
MODELS = {"qwen": "Qwen/Qwen2.5-Coder-7B-Instruct", "deepseek": "deepseek-ai/deepseek-coder-6.7b-instruct",
          "granite": "ibm-granite/granite-8b-code-instruct-4k"}
GEN_ARGS = dict(max_new_tokens=1536, do_sample=True, temperature=0.2, top_p=0.95)
PROMPTS = []
for f in ["prompts.json", "prompts_math.json", "prompts_cli.json", "prompts_csv.json", "prompts_codec.json"]:
    PROMPTS += json.loads(Path("experiments/llm_corpus", f).read_text())
assert len(PROMPTS) == 102, len(PROMPTS)       # fixed budget: 102 x 3 = 306 classes
for fam in MODELS: restore(f"experiments/llm_corpus/generated_{fam}")
print(len(PROMPTS), "prompts x", len(MODELS), "families =", len(PROMPTS) * len(MODELS), "classes")'''),
    ("code", '''def extract_java(t):
    b = re.findall(r"```(?:java)?\\s*\\n(.*?)```", t, re.S)
    return max(b, key=len) if b else t
for fam, mid in MODELS.items():
    out = Path(f"experiments/llm_corpus/generated_{fam}"); out.mkdir(parents=True, exist_ok=True)
    todo = [p for p in PROMPTS if not (out / p["bug"] / (p["class"] + "LLMTest.raw.txt")).exists()]
    print(fam, ":", len(PROMPTS) - len(todo), "already generated (checkpoint),", len(todo), "to go")
    if todo:
        tok = AutoTokenizer.from_pretrained(mid, revision=REVISIONS[mid])
        mdl = AutoModelForCausalLM.from_pretrained(mid, revision=REVISIONS[mid], torch_dtype=torch.float16, device_map="auto")
        for n, p in enumerate(todo):
            set_seed(20261221)                    # same seed for every prompt: one completion, never resampled
            ids = tok.apply_chat_template([{"role": "user", "content": p["prompt"]}], add_generation_prompt=True,
                                          return_tensors="pt").to(mdl.device)
            t0 = datetime.datetime.now()
            g = mdl.generate(ids, pad_token_id=tok.eos_token_id, **GEN_ARGS)
            raw = tok.decode(g[0, ids.shape[1]:], skip_special_tokens=True)
            cls = p["class"] + "LLMTest"
            code = re.sub(r"public\\s+class\\s+\\w+", f"public class {cls}", extract_java(raw), count=1)
            if not code.lstrip().startswith("package"):
                code = f"package {p['package']};\\n\\n" + code
            d = out / p["bug"]; d.mkdir(exist_ok=True)
            (d / f"{cls}.java").write_text(code)
            (d / f"{cls}.meta.json").write_text(json.dumps({"seconds": (datetime.datetime.now() - t0).total_seconds(),
                                                             "new_tokens": int(g.shape[1] - ids.shape[1])}))
            (d / f"{cls}.raw.txt").write_text(raw)          # written last: marks the prompt as done
            if n % 10 == 9: persist(f"experiments/llm_corpus/generated_{fam}")
        del mdl; free_gpu()
    tests = [{"bug": p["bug"], "package": p["package"], "class": p["class"] + "LLMTest",
              "file": f"{p['bug']}/{p['class']}LLMTest.java"} for p in PROMPTS]
    (out / "manifest.json").write_text(json.dumps({"generator": f"{mid}@{REVISIONS[mid]}", "generation": GEN_ARGS,
        "seed": 20261221, "k": 1, "protocol": "campaign/preregistration/E6_llm_generation.md (102 prompts, buggy focal method + Javadoc only)",
        "tests": tests}, indent=1))
    (out / "RUN_INFO.json").write_text(json.dumps({**RUN_INFO, "backend": "hf", "notebook": "10", "model": mid}, indent=1))
    persist(f"experiments/llm_corpus/generated_{fam}")'''),
    ("markdown", "## Differential execution (CPU; the GPU is no longer needed)"),
    ("code", '''subprocess.run(["apt-get", "-qq", "install", "-y", "patch", "unzip"], check=False)
r = subprocess.run(["bash", "scripts/setup_toolchain.sh", str(BASE / "toolchain")], capture_output=True, text=True)
print(r.stdout[-500:], r.stderr[-1500:]); assert r.returncode == 0
os.environ["GO_TOOLCHAIN"] = str(BASE / "toolchain")
restore("results/genuine_llm_generation")
for fam in MODELS:
    r = subprocess.run([sys.executable, "experiments/llm_corpus/run_e6.py", "--family", fam], capture_output=True, text=True)
    print(r.stdout[-2000:], r.stderr[-1000:])
    persist("results/genuine_llm_generation")'''),
    ("code", '''# compile / execution census per family (every class accounted for)
import collections
for fam in MODELS:
    c = collections.Counter()
    for f in Path("results/genuine_llm_generation/processed").glob(f"{fam}_*/*.json"):
        d = json.loads(f.read_text()); c[d.get("status", "?")] += 1
    print(fam, dict(c), "total", sum(c.values()))'''),
    ("code", '''r = subprocess.run([sys.executable, "campaign/experiments/exp_final_genuine.py"], capture_output=True, text=True)
print(r.stdout[-6000:], r.stderr[-1500:])
shutil.copytree("campaign/results/EXP-F-02", "results/genuine_llm_generation/analysis", dirs_exist_ok=True)
persist("results/genuine_llm_generation")'''),
    ("code", export_cell("colab_10_e6", ["experiments/llm_corpus/generated_qwen", "experiments/llm_corpus/generated_deepseek",
                                         "experiments/llm_corpus/generated_granite", "results/genuine_llm_generation",
                                         "campaign/results/EXP-F-02"])),
])

# ============================== 11 ==========================================================================
n11 = nb([
    ("markdown", "# 11 — Advanced competitors B5–B7 on identical populations\n" + STATUS_11 +
     "\n**Frozen protocol:** `campaign/preregistration/F_advanced_benchmark.md` (+ amendment A1). Competitors: "
     "B5 UniXcoder frozen encoder + logistic head; B5 fine-tuned UniXcoder classifier; B6 DeBERTa-v3 NLI (zero-shot); "
     "B7 LLM judges Qwen2.5-Coder-7B-Instruct, DeepSeek-Coder-6.7B-Instruct, Granite-8B-Code-Instruct (4-bit NF4, greedy, "
     "fixed prompt `experiments/advanced/judge_prompt.txt`, raw responses saved, unparsable answers never repaired → "
     "review). Thresholds chosen on GO-D4J only; E5 scored once. GraphOracle-AI models are frozen and untouched.\n\n"
     "**Hardware.** T4 suffices for B5/B6 (≈ 20 min incl. fine-tuning); B7 ≈ 1–2 s per oracle on L4 (1,013 oracles × 3 "
     "models ≈ 1.5–3 h). Each competitor is checkpointed: judges append each raw response as it is produced and resume "
     "after an interruption; a competitor with a complete `RUN_INFO.json` is skipped.\n\n"
     "**Outputs.** `results/advanced_comparisons/<tag>/` and `campaign/results/EXP-F-01/` (comparison with matched "
     "coverage 0.40, matched review budget 148, bug-cluster bootstrap, Holm) → archive `colab_11_competitors_<UTC>.zip`."),
    ("code", PARAMS), ("code", SETUP),
    ("code", '''restore("results/advanced_comparisons")
def done(tag):
    f = Path("results/advanced_comparisons") / tag / "RUN_INFO.json"
    if not f.exists(): return False
    ri = json.loads(f.read_text()); return ri.get("backend") == "hf" and not ri.get("limited_debug_run")
JOBS = [("B5_encoder_frozen_head", ["experiments/advanced/encoder_baselines.py", "--method", "frozen_head"], 4),
        ("B6_nli", ["experiments/advanced/encoder_baselines.py", "--method", "nli"], 2),
        ("B5_encoder_finetuned", ["experiments/advanced/encoder_baselines.py", "--method", "finetuned"], 10),
        ("B7_judge_qwen", ["experiments/advanced/llm_judge.py", "--family", "qwen"], 8),
        ("B7_judge_deepseek", ["experiments/advanced/llm_judge.py", "--family", "deepseek"], 8),
        ("B7_judge_granite", ["experiments/advanced/llm_judge.py", "--family", "granite"], 9)]
for tag, cmd, need_gb in JOBS:
    if done(tag):
        print("skip (complete):", tag); continue
    if VRAM_GB < need_gb:
        print(f"SKIP {tag}: needs ~{need_gb} GB VRAM, have {VRAM_GB:.0f} GB"); continue
    print("running", tag, flush=True)
    r = subprocess.run([sys.executable] + cmd, capture_output=True, text=True)
    print(tag, "exit", r.returncode, r.stdout[-1500:], r.stderr[-1500:])
    ri = Path("results/advanced_comparisons") / tag / "RUN_INFO.json"
    if ri.exists():
        j = json.loads(ri.read_text()); j.update({k: RUN_INFO[k] for k in ("gpu", "vram_gb", "torch", "transformers", "repo_revision")})
        ri.write_text(json.dumps(j, indent=1))
    persist("results/advanced_comparisons"); free_gpu()
# ---- corpus II (unseen projects): same model, prompt and development-selected c*; nothing refitted on it
for tag in ("B7_judge_qwen", "B7_judge_deepseek", "B7_judge_granite"):
    d = Path("results/advanced_comparisons") / tag
    if not done(tag) or (d / "e7_predictions.csv").exists():
        continue
    print("scoring corpus II with", tag, flush=True)
    r = subprocess.run([sys.executable, "experiments/advanced/score_population.py", "--tag", tag, "--population", "e7"],
                       capture_output=True, text=True)
    print(tag, "e7 exit", r.returncode, r.stdout[-800:], r.stderr[-1500:])
    persist("results/advanced_comparisons"); free_gpu()'''),
    ("code", '''for s in ["campaign/experiments/exp_final_benchmark.py", "campaign/experiments/make_final_figures.py"]:
    r = subprocess.run([sys.executable, s], capture_output=True, text=True); print(r.stdout[-8000:], r.stderr[-1500:])
persist("campaign/results/EXP-F-01")'''),
    ("code", export_cell("colab_11_competitors", ["results/advanced_comparisons", "campaign/results/EXP-F-01",
                                                  "results/publication_figures/e5_risk_coverage.pdf"])),
])

for name, n in (("09_semantic_encoder_colab.ipynb", n09), ("10_open_weight_llm_generation_colab.ipynb", n10),
                ("11_advanced_llm_judges.ipynb", n11)):
    (ROOT / "notebooks" / name).write_text(json.dumps(n, indent=1))
    print("written", name)
