#!/usr/bin/env python3
"""E6 execution driver (pre-registered, campaign/preregistration/E6_llm_generation.md).

For one generator family, splits experiments/llm_corpus/generated_<family>/manifest.json by project and runs
run_llm_corpus.py once per project with that project's Defects4J jars (GO_JARS), writing
results/genuine_llm_generation/processed/<family>_<project>/<bug>.json and a log. Every generated class is executed
(no selection); compilation failures and exclusions are kept in the per-bug records. Re-running resumes.
Toolchain locations come from GO_TOOLCHAIN (layout created by scripts/setup_toolchain.sh) or the defaults of
java-analyzer/goanalyzer/execution.py and experiments/build_dataset.py.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument("--family", required=True)
ap.add_argument("--generated", default=None, help="default: experiments/llm_corpus/generated_<family>")
ap.add_argument("--out-root", default=str(ROOT / "results/genuine_llm_generation/processed"))
ap.add_argument("--projects", nargs="*", default=None)
a = ap.parse_args()
gen = Path(a.generated or ROOT / f"experiments/llm_corpus/generated_{a.family}")
man = json.loads((gen / "manifest.json").read_text())
tc = os.environ.get("GO_TOOLCHAIN")
by = {}
for e in man["tests"]:
    by.setdefault(e["bug"].split("-")[0], []).append(e)
for pj, tests in sorted(by.items()):
    if a.projects and pj not in a.projects:
        continue
    sub = gen / f"_by_project/{pj}"
    sub.mkdir(parents=True, exist_ok=True)
    for e in tests:
        link = sub / e["bug"]
        if not link.exists():
            link.symlink_to((gen / e["bug"]).resolve(), target_is_directory=True)
    (sub / "manifest.json").write_text(json.dumps({**man, "tests": tests}, indent=1))
    out = Path(a.out_root) / f"{a.family}_{pj}"
    out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    if tc:
        env.setdefault("GO_JDK_HOME", f"{tc}/jdk8")
        env.setdefault("GO_JACOCO", f"{tc}/jacoco/lib")
        env.setdefault("GO_D4J", f"{tc}/defects4j/framework/projects")
        env.setdefault("GO_THIRD_PARTY", tc)
        env["GO_JARS"] = f"{tc}/jars_{pj}" if Path(f"{tc}/jars_{pj}").exists() else f"{tc}/jars"
    elif Path(f"/opt/tools/jars_{pj}").exists():
        env["GO_JARS"] = f"/opt/tools/jars_{pj}"
    env["GO_TYPE_AWARE"] = "1"
    print(f"[E6] {a.family} {pj}: {len(tests)} classes -> {out}", flush=True)
    with open(out / "run.log", "a") as lg:
        r = subprocess.run([sys.executable, str(ROOT / "experiments/llm_corpus/run_llm_corpus.py"),
                            "--generated", str(sub), "--out", str(out)], env=env, stdout=lg, stderr=subprocess.STDOUT)
    print(f"[E6] {a.family} {pj}: exit {r.returncode}", flush=True)
