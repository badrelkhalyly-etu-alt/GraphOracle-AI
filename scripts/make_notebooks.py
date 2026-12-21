#!/usr/bin/env python3
"""Generates notebooks/0X_*.ipynb. Every notebook imports the repository code (no duplicated
algorithms) and works both locally and on Google Colab (first cell clones the repository)."""
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
NB = ROOT / "notebooks"
NB.mkdir(exist_ok=True)

SETUP = '''# --- environment: local clone or Google Colab -------------------------------------------
import os, sys, subprocess, pathlib
IN_COLAB = "google.colab" in sys.modules
REPO_URL = os.environ.get("GRAPHORACLE_REPO_URL", "")  # set to the public repository URL once released
if IN_COLAB and not pathlib.Path("graphoracle-ai").exists():
    if not REPO_URL:
        raise SystemExit("Set GRAPHORACLE_REPO_URL (os.environ) to the repository URL, or upload the repository archive.")
    subprocess.run(["git", "clone", REPO_URL, "graphoracle-ai"], check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "graphoracle-ai/requirements.txt"], check=True)
ROOT = pathlib.Path("graphoracle-ai").resolve() if IN_COLAB else pathlib.Path.cwd().resolve().parent
sys.path[:0] = [str(ROOT / "java-analyzer"), str(ROOT / "decision-engine"), str(ROOT / "experiments")]
os.chdir(ROOT)
print("repository:", ROOT)'''


def nb(name, title, objective, prereq, cells):
    n = nbf.v4.new_notebook()
    n.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    n.cells = [nbf.v4.new_markdown_cell(f"# {title}\n\n**Scientific objective.** {objective}\n\n**Prerequisites.** {prereq}\n\n"
                                         "**Reproducibility.** Run *Restart & Run All* from a clean kernel; all randomness is seeded "
                                         "(seed 20261221). CPU is sufficient. Outputs are read from / written to `results/` and "
                                         "`datasets/` of the repository, never invented: if an input is missing the notebook stops with an explicit error."),
               nbf.v4.new_code_cell(SETUP)]
    for kind, src in cells:
        n.cells.append(nbf.v4.new_markdown_cell(src) if kind == "md" else nbf.v4.new_code_cell(src))
    nbf.write(n, NB / name)


nb("01_dataset_collection.ipynb", "01 — Dataset collection and provenance",
   "Describe GO-D4J: which Defects4J bugs were considered, which were included or excluded and why, and the composition of candidate oracles.",
   "Stored dataset in `datasets/processed/` (rebuilding requires `scripts/fetch_third_party.sh` and JDK 8).",
   [("code", '''import json, glob, collections, pandas as pd
rows = []
for f in sorted(glob.glob("datasets/processed/lang/*.json")) + sorted(glob.glob("datasets/processed/math/*.json")):
    d = json.load(open(f))
    rows.append({k: d.get(k) for k in ("project", "bug", "status", "reason", "n_instances", "report_id", "revision_buggy", "revision_fixed")})
log = pd.DataFrame(rows)
print(log.groupby(["project", "status"]).size())
log[log.status != "ok"][["project", "bug", "reason"]]'''),
    ("md", "Composition of oracles by origin (`variant`) and differential outcome (buggy → fixed). `dev` = developer assertion; `obs` = implementation-derived oracle (expected value replaced by the value observed on the defective code); `flip`/`swap`/`off1` = plausible wrong oracles."),
    ("code", '''insts = [i for f in glob.glob("datasets/processed/lang/*.json") for i in json.load(open(f)).get("instances", [])]
pd.crosstab(pd.Series([i["variant"] for i in insts], name="origin"), pd.Series([i["label_cell"] for i in insts], name="buggy->fixed"))''')])

nb("02_bug_reproduction_and_ground_truth.ipynb", "02 — Bug reproduction and differential ground truth",
   "Show, for one real bug, the repeated execution of developer trigger tests on the buggy and fixed versions and the per-assertion differential labels.",
   "Stored bug records. Live re-execution additionally needs JDK 8 + `third_party/` (set `RERUN = True`).",
   [("code", '''RERUN = False   # True => re-executes the whole pipeline for this bug (needs JDK 8 and third_party/)
BUG = "Lang-1"
import json, subprocess, sys
if RERUN:
    subprocess.run([sys.executable, "experiments/build_dataset.py", "--bugs", BUG.split("-")[1], "--out", "/tmp/go-rerun"], check=True)
    rec = json.load(open(f"/tmp/go-rerun/lang/{BUG}.json"))
else:
    rec = json.load(open(f"datasets/processed/lang/{BUG}.json"))
print(rec["report_id"], rec["report_url"]); print("buggy", rec["revision_buggy"], "fixed", rec["revision_fixed"])
print(json.dumps(rec["developer_tests"], indent=1))'''),
    ("md", "Labelling rule: an oracle is VALID iff it passes on the fixed (reference) version in both runs, INVALID iff it fails there in both runs; oracles erroring on the reference, unreached or flaky are excluded (counts below)."),
    ("code", '''import pandas as pd
print(rec["excluded_oracles"])
pd.DataFrame([{k: i[k] for k in ("test_method", "assert_text", "variant", "exec_buggy", "label_cell", "label")} for i in rec["instances"]])''')])

nb("03_cfg_and_semantic_graph_extraction.ipynb", "03 — CFG extraction and feature engineering",
   "Extract the statement-level CFG of a focal method, export it (JSON/GraphML) and compute the evidence features X = Phi(R, T, A, G, E).",
   "None beyond requirements.txt.",
   [("code", '''from goanalyzer.cfg import cfg_from_source, bounded_paths
src = open("java-analyzer/tests/fixtures/Fixtures.java").read()
g = cfg_from_source(src, "forBreakContinue")
print(g.metrics()); print(len(bounded_paths(g)), "bounded entry-exit paths")
open("/tmp/forBreakContinue.graphml", "w").write(g.to_graphml())'''),
    ("code", '''import json
from goengine.features import Evidence, graph_features, requirement_alignment, scalar_features
rec = json.load(open("datasets/processed/lang/Lang-1.json"))
inst = rec["instances"][0]
print(inst["focal"]["signature"], inst["cfg"]["metrics"])
print(graph_features(Evidence(inst)))
print(requirement_alignment(Evidence(inst)))
names, X, groups = scalar_features(rec["instances"]); print(X.shape, groups.keys())''')])

nb("04_baseline_training.ipynb", "04 — Model training and calibration (Tier 1)",
   "Train the deployable verifier with nested grouped validation (model family, C, Platt scaling and abstention threshold chosen on inner out-of-fold predictions) and inspect calibration.",
   "Stored dataset. Tier 2/3 (pretrained encoder, QLoRA) cells are provided for a GPU Colab runtime and are skipped automatically elsewhere.",
   [("code", '''import subprocess, sys, json
subprocess.run([sys.executable, "experiments/train_final.py"], check=True)
print(json.load(open("models/tier1_b7_full.card.json")))'''),
    ("code", '''from goengine.models import ProbModel
m = ProbModel.load("models/tier1_b7_full.pkl")
print("family:", m.family, "C:", m.C, "Platt:", m.platt, "tau:", m.tau)
sorted(m.selection.items(), key=lambda kv: kv[1])[:5]'''),
    ("md", "### Tier 2 / Tier 3 (conditional)\nA pretrained code encoder and QLoRA on Qwen3-4B require Hugging Face downloads and a GPU. They are **not** part of the reported results: in the build environment Hugging Face was unreachable and the Tier-1 model is the smallest model that answers the RQs. The cell below runs only when a GPU and `transformers` are present."),
    ("code", '''try:
    import torch, transformers  # noqa: F401
    HAS_GPU = torch.cuda.is_available()
except ImportError:
    HAS_GPU = False
print("Tier 2/3 skipped (no GPU / transformers)" if not HAS_GPU else "GPU found: see experiments/tier2_encoder.py")''')])

nb("05_comparative_evaluation.ipynb", "05 — Baseline comparison (RQ1–RQ3)",
   "Compare operational filters (pass/fail, coverage, mutation), deterministic rules and probabilistic verifiers on identical bug-grouped folds.",
   "`results/` produced by `make experiments` (set RERUN to recompute, ~30 min CPU).",
   [("code", '''RERUN = False
import subprocess, sys, pandas as pd
if RERUN:
    subprocess.run([sys.executable, "experiments/run_experiments.py", "--repeats", "3"], check=True)
s = pd.read_csv("results/tables/summary_mean.csv").set_index("method")
s[["decision_coverage", "selective_risk", "macro_f1", "accuracy_effective", "false_acceptance_rate", "false_rejection_rate", "bug_detection_rate"]].round(3)'''),
    ("code", '''pd.read_csv("results/tables/bootstrap_ci_repeat0.csv").round(3)''')])

nb("06_ablation_and_statistical_analysis.ipynb", "06 — Ablation and statistical analysis (RQ2, RQ4)",
   "Quantify the contribution of each evidence channel (CFG, requirement, execution, calibration/abstention) at matched coverage, and test paired differences.",
   "`results/`.",
   [("code", '''import pandas as pd
s = pd.read_csv("results/tables/summary_mean.csv").set_index("method")
abl = ["B7_full", "A1_noCFG", "A2_noReq", "A3_noExec", "A4_noCalib"]
s.loc[abl, ["aurc", "risk_at_cov80", "risk_at_cov90", "full_cov_accuracy", "brier", "ece", "decision_coverage", "selective_risk"]].round(3)'''),
    ("code", '''pd.read_csv("results/tables/paired_tests_repeat0.csv").round(4)'''),
    ("code", '''from IPython.display import Image
Image("results/figures/risk_coverage.png")'''),
    ("md", "### Consolidation: CFG representation and calibration studies\nProduced by `experiments/consolidation.py` (grouped CV, inner out-of-fold calibration only)."),
    ("code", '''c = pd.read_csv("results/consolidation/cfg_and_calibration_study.csv")
c.set_index(["view", "calib", "rule"])[["decision_coverage", "selective_risk", "false_acceptance_rate", "aurc", "brier", "ece"]].round(3)'''),
])

nb("07_external_validation_and_adapters.ipynb", "07 — External validation",
   "Apply models trained on GO-D4J/Lang, unchanged, to (E1) GO-D4J/Math, (E2) the Molinelli et al. (ASE 2025) oracle dataset through a schema adapter, and (E3) genuinely LLM-generated tests.",
   "`datasets/processed/math`, `datasets/processed/llm_lang`; E2 is not redistributed (no licence): rebuild it with `scripts/fetch_third_party.sh` and `datasets/adapters/molinelli_ase2025.py` before setting RERUN.",
   [("code", '''RERUN = False
import subprocess, sys, pandas as pd
if RERUN:
    subprocess.run([sys.executable, "experiments/external_validation.py"], check=True)
e = pd.read_csv("results/tables/external_validation.csv")
e[["dataset", "method", "n", "decision_coverage", "selective_risk", "macro_f1", "false_acceptance_rate", "false_rejection_rate", "aurc"]].round(3)'''),
    ("md", "### E3 — LLM-generated tests (never used for training)"),
    ("code", '''pd.read_csv("results/consolidation/llm_corpus_eval.csv").set_index(["method", "calib", "rule"])[["n", "decision_coverage", "selective_risk", "false_rejection_rate", "full_cov_accuracy"]].round(3)''')])

nb("08_interactive_demonstration.ipynb", "08 — Defense demonstration",
   "Walk through three oracles: a green test that is wrong (sent to human review rather than accepted), a red test that is right (reported as a bug finding), and an uncertain case, with typed Boolean/Choice/Score decisions.",
   "`results/raw/heldout_verifications_B7_r0.jsonl` (held-out fold models).",
   [("code", '''import json, glob
ver = {json.loads(l)["instance_id"]: json.loads(l) for l in open("results/raw/heldout_verifications_B7_r0.jsonl")}
insts = {i["instance_id"]: i for f in glob.glob("datasets/processed/lang/*.json") for i in json.load(open(f)).get("instances", [])}
def show(iid):
    i, v = insts[iid], ver[iid]
    print(i["assert_text"]); print("  outcome on code under test:", i["exec_buggy"], "| ground truth:", i["label"], i["label_cell"])
    print("  verdict:", v["verdict"]["choice"], "action:", v["action"]["choice"], "| tau=%.3f" % v["threshold"])
    for s in v["scores"]: print("   score %-34s %.3f (%s)" % (s["name"], s["value"], s["kind"]))
    for b in v["booleans"]: print("   bool  %-62s %s" % (b["question"], b["value"]))
    print("  top evidence:", [(n, round(c, 3)) for n, c in v["explanation"][:4]]); print()
pick = lambda cond: next(k for k in ver if k in insts and cond(insts[k], ver[k]))
# green but wrong: an implementation-derived oracle passes on the defective code. Pass/fail filtering accepts it;
# GraphOracle-AI does not recognise it automatically (see paper, RQ3) but routes it to human review instead of accepting it
show(pick(lambda i, v: i["exec_buggy"] == "P" and i["label"] == "INVALID" and v["verdict"]["choice"] == "UNKNOWN"))
show(pick(lambda i, v: i["exec_buggy"] != "P" and i["label"] == "VALID" and v["action"]["choice"] == "BUG_FINDING"))
show(pick(lambda i, v: v["verdict"]["choice"] == "UNKNOWN"))''')])
print("notebooks written")
