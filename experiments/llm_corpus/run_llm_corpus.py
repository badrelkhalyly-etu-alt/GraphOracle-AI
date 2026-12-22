#!/usr/bin/env python3
"""Execute genuine LLM-generated test classes on Defects4J buggy and fixed versions.

For each generated class: (1) compile it unmodified against both versions (compilation
rate); (2) instrument every assertion as a soft assertion; (3) run every test method twice
on each version (stability), with JaCoCo on the buggy version; (4) label each oracle by
differential execution exactly as in GO-D4J (VALID iff it passes on the fixed version in both
runs); (5) keep inference-time evidence from the buggy version only. Output instances carry
variant="llm" and the generator provenance; they are never mixed with GO-D4J training data.
"""
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "java-analyzer"), str(ROOT / "experiments")]
from goanalyzer.parse import parse, iter_methods  # noqa: E402
from goanalyzer.cfg import build_cfg  # noqa: E402
from goanalyzer.instrument import extract_assertions, instrument  # noqa: E402
from goanalyzer import execution as ex  # noqa: E402
from build_dataset import D4J, REPOS, layout, materialise, sh, SourceIndex, agg_outcome  # noqa: E402

import argparse  # noqa: E402
_ap = argparse.ArgumentParser()
_ap.add_argument("--generated", default=str(ROOT / "experiments/llm_corpus/generated"),
                 help="directory with <bug>/<Class>LLMTest.java and manifest.json")
_ap.add_argument("--out", default=str(ROOT / "datasets/processed/llm_lang"))
_args, _ = _ap.parse_known_args()
GEN = Path(_args.generated)
OUT = Path(_args.out)
WORK = Path("/tmp/go-llm")


def run_one(entry, rows, provenance):
    bug = entry["bug"]
    project = bug.split("-")[0]
    bid = int(bug.split("-")[1])
    _, rb, rf = rows[project][str(bid)][:3]
    work = WORK / bug
    if work.exists():
        shutil.rmtree(work)
    fixed, buggy = work / "fixed", work / "buggy"
    materialise(REPOS[project], rf, fixed)
    shutil.copytree(fixed, buggy)
    sh(f"patch -p1 -s --no-backup-if-mismatch -d {buggy} < {D4J / project / 'patches' / f'{bid}.src.patch'}")
    src_dir, test_dir = layout(project, rf, rb)
    runtime = ex.runtime_classes(WORK)
    fqn = entry["package"] + "." + entry["class"]
    rel = fqn.replace(".", "/") + ".java"
    gsrc = (GEN / entry["file"]).read_text()
    log = {"bug": bug, "class": fqn}
    # (1) raw compilation
    for ver, d in (("buggy", buggy), ("fixed", fixed)):
        ov = work / f"raw_{ver}"
        (ov / rel).parent.mkdir(parents=True, exist_ok=True)
        (ov / rel).write_text(gsrc)
        cr = ex.compile_tests([ov / rel], [ov, d / test_dir, d / src_dir], work / f"cls_raw_{ver}", runtime)
        log[f"compiles_{ver}"] = cr.returncode == 0
        if cr.returncode != 0:
            log[f"compile_error_{ver}"] = cr.stderr[-1200:]
    if not (log["compiles_buggy"] and log["compiles_fixed"]):
        log["status"] = "compilation_failed"
        return log, []
    tmethods = [m.name for m in iter_methods(parse(gsrc)) if m.is_test and "." not in m.class_name]
    dev = extract_assertions(gsrc, fqn, set(tmethods))
    log["n_test_methods"], log["n_assertions"] = len(tmethods), len(dev)
    tests_arg = [f"{fqn}::{m}" for m in tmethods]
    runs = {}
    for ver, d in (("buggy", buggy), ("fixed", fixed)):
        ov = work / f"ov_{ver}"
        (ov / rel).parent.mkdir(parents=True, exist_ok=True)
        (ov / rel).write_text(instrument(gsrc, dev, []))
        cr = ex.compile_tests([ov / rel], [ov, d / test_dir, d / src_dir], work / f"cls_{ver}", runtime)
        if cr.returncode != 0:
            log["status"] = "instrumented_compilation_failed"
            log["detail"] = cr.stderr[-800:]
            return log, []
        rr = []
        for k in range(2):
            recs, _ = ex.run_tests(work / f"cls_{ver}", runtime, tests_arg, work / f"{ver}_{k}.jsonl")
            agg = {}
            for r in recs:
                for aid, lst in r["asserts"].items():
                    agg[aid] = agg_outcome([tuple(x) for x in lst])
            rr.append(agg)
        runs[ver] = rr
    coverage = {}
    for t in tests_arg:
        exf = work / f"jacoco_{t.split('::')[1]}.exec"
        ex.run_tests(work / "cls_buggy", runtime, [t], work / "cov.jsonl", jacoco_exec=exf)
        if exf.exists():
            coverage[t.split("::")[1]] = ex.jacoco_lines(exf, work / "cls_buggy", buggy / src_dir, work)
    index = SourceIndex(buggy / src_dir)
    focal_guess = entry["class"].replace("LLMTest", "")
    insts, excl = [], {"flaky": 0, "error_on_fixed": 0, "not_reached": 0, "unresolved_focal": 0,
                       "unresolved_focal_outcome_on_fixed": {}}
    for a in dev:
        b = [r.get(a.id, "N") for r in runs["buggy"]]
        f = [r.get(a.id, "N") for r in runs["fixed"]]
        if "N" in b + f:
            excl["not_reached"] += 1
            continue
        if "E" in f:
            excl["error_on_fixed"] += 1
            continue
        if len(set(b)) > 1 or len(set(f)) > 1:
            excl["flaky"] += 1
            continue
        path, m, how = index.resolve(a.qualified_calls, focal_guess)
        if m is None and os.environ.get("GO_TYPE_AWARE", "1") == "1":
            from goanalyzer.resolve import TypeAwareResolver
            path, m, how = TypeAwareResolver(index).resolve(a.actual, gsrc, a.test_method, a.stmt_start)
        if m is None:
            excl["unresolved_focal"] += 1
            u = excl["unresolved_focal_outcome_on_fixed"]
            u[f[0]] = u.get(f[0], 0) + 1   # recorded so that excluded invalid oracles stay visible
            continue
        relp = str(path.relative_to(buggy / src_dir))
        cov = coverage.get(a.test_method, {}).get(relp, {})
        msrc, _ = index.methods(path)
        insts.append({
            "instance_id": f"{bug}:LLM:{a.id}", "project": project, "bug": bug, "bug_num": bid,
            "test_class": fqn, "test_method": a.test_method, "assert_id": a.id,
            "variant": "llm", "parent": a.id, "generator": provenance,
            "assert_kind": a.kind, "assert_text": a.text, "expected": a.expected, "actual": a.actual,
            "message": a.message, "traced_from": a.traced_from,
            "focal": {"file": relp, "class": m.class_name, "method": m.name, "signature": m.signature,
                      "start_line": m.start_line, "end_line": m.end_line, "resolution": how},
            "requirement": m.javadoc,
            "method_source": "\n".join(msrc.splitlines()[m.start_line - 1:m.end_line]),
            "cfg": build_cfg(m.node, m.signature).to_dict(),
            "coverage": {str(k): v for k, v in cov.items() if m.start_line <= k <= m.end_line},
            "exec_buggy": b[0],
            "label_exec_fixed": f[0], "label": "VALID" if f[0] == "P" else "INVALID",
            "label_cell": ("F" if b[0] == "E" else b[0]) + f[0],
        })
    log.update(status="ok", n_instances=len(insts), excluded_oracles=excl)
    shutil.rmtree(work, ignore_errors=True)
    return log, insts


def main():
    man = json.loads((GEN / "manifest.json").read_text())
    rows = {pj: {r.split(",")[0]: r.split(",") for r in (D4J / pj / "active-bugs.csv").read_text().splitlines()[1:]}
            for pj in sorted({e["bug"].split("-")[0] for e in man["tests"]})}
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    for e in man["tests"]:
        if (OUT / f"{e['bug']}.json").exists():   # checkpoint: a bug already executed is never re-run
            print(e["bug"], "skip (done)", flush=True)
            continue
        log, insts = run_one(e, rows, man["generator"])
        log["instances"] = insts
        log["generator"] = man["generator"]
        (OUT / f"{e['bug']}.json").write_text(json.dumps(log, indent=1))
        print(e["bug"], log["status"], log.get("n_instances", 0), log.get("excluded_oracles", ""), flush=True)


if __name__ == "__main__":
    main()
