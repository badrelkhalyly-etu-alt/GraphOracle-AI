#!/usr/bin/env python3
"""Build the verified real-bug oracle dataset (GO-D4J) from Defects4J metadata.

For every bug B of a project:
 1. materialise the FIXED revision (git archive) and derive the BUGGY version by applying
    Defects4J's isolated src.patch (Defects4J convention: tests always from the fixed rev);
 2. verify the developer trigger tests: must FAIL/ERROR on buggy and PASS on fixed in two
    repeated runs each (otherwise the bug is excluded and the reason is logged);
 3. extract the assertions of the trigger test methods and instrument them as soft
    assertions; run on buggy (with JaCoCo coverage per test method) to observe values;
 4. generate candidate-oracle variants (obs / flip / swap / off1) and run developer
    oracles + variants twice on buggy and twice on fixed;
 5. label each oracle: VALID if it passes on the fixed reference in both runs, INVALID if
    it fails there in both runs; flaky / erroring / unreached oracles are excluded;
 6. store inference-time evidence only from the buggy (= implementation under test)
    version: focal method source, its Javadoc (requirement), its CFG, coverage of the
    focal CFG by the test on the buggy version, and the oracle's outcome on the buggy
    version. Fixed-version information is stored ONLY in the `label*` fields.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "java-analyzer"), str(ROOT / "decision-engine")]

from goanalyzer.parse import parse, iter_methods, text, walk  # noqa: E402
from goanalyzer.cfg import build_cfg  # noqa: E402
from goanalyzer.resolve import TypeAwareResolver
from goanalyzer.instrument import extract_assertions, make_variants, instrument  # noqa: E402
from goanalyzer import execution as ex  # noqa: E402

import os
D4J = Path(os.environ.get("GO_D4J", "/opt/data/defects4j/framework/projects"))
_TP = Path(os.environ.get("GO_THIRD_PARTY", "/opt/data"))
REPOS = {"Lang": _TP / "commons-lang", "Math": _TP / "commons-math", "Cli": _TP / "commons-cli",
         "Csv": _TP / "commons-csv", "Codec": _TP / "commons-codec",
         # E7 (pre-registered unseen projects)
         "Gson": _TP / "gson", "JacksonCore": _TP / "jackson-core", "Compress": _TP / "commons-compress"}


def sh(cmd, **kw):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True, **kw)


def layout(project: str, rev_fixed: str, rev_buggy: str) -> tuple[str, str]:
    rows = {}
    with open(D4J / project / "dir-layout.csv") as f:
        for r in csv.reader(f):
            rows[r[0]] = (r[1], r[2])
    return rows.get(rev_fixed) or rows.get(rev_buggy) or ("src/main/java", "src/test/java")


def trigger_tests(project: str, bid: int) -> list[tuple[str, str]]:
    out = []
    for ln in (D4J / project / "trigger_tests" / str(bid)).read_text(errors="replace").splitlines():
        if ln.startswith("--- "):
            c, m = ln[4:].strip().split("::")
            out.append((c, m))
    return out


def materialise(repo: Path, rev: str, dst: Path):
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)
    r = sh(f"git -C {repo} archive {rev} | tar -x -C {dst}")
    if r.returncode != 0:
        raise RuntimeError("archive failed: " + r.stderr)
    # Maven-filtered sources (e.g. Jackson's PackageVersion.java.in): generate them as the projects' builds do
    for tpl in dst.rglob("*.java.in"):
        if "/src/main/" not in str(tpl):
            continue
        pkg = ".".join(tpl.relative_to(dst).parts[tpl.relative_to(dst).parts.index("java") + 1:-1])
        txt = tpl.read_text(errors="replace")
        for k, v in {"@package@": pkg, "@projectversion@": "0.0.0-SNAPSHOT", "@projectgroupid@": "com.fasterxml.jackson.core",
                     "@projectartifactid@": "jackson-core"}.items():
            txt = txt.replace(k, v)
        tpl.with_suffix("").write_text(txt)


class SourceIndex:
    """Index of the implementation under test (buggy version)."""

    def __init__(self, src_root: Path):
        self.root = src_root
        self.by_simple: dict[str, list[Path]] = {}
        for p in src_root.rglob("*.java"):
            self.by_simple.setdefault(p.stem, []).append(p)
        self._cache: dict[Path, tuple[str, list]] = {}

    def methods(self, path: Path):
        if path not in self._cache:
            src = path.read_text(errors="replace")
            self._cache[path] = (src, list(iter_methods(parse(src))))
        return self._cache[path]

    def resolve(self, qualified_calls: list[str], focal_guess: str):
        """Return (path, MethodInfo, how) for the first resolvable invocation."""
        for q in qualified_calls:
            recv_name, _, argc = q.rpartition("/")
            recv, _, name = recv_name.rpartition(".")
            argc = int(argc)
            candidates = []
            if recv and recv[0].isupper() and recv in self.by_simple:
                candidates = [(p, "receiver-class") for p in self.by_simple[recv]]
            elif focal_guess in self.by_simple:
                candidates = [(p, "test-name-convention") for p in self.by_simple[focal_guess]]
            for p, how in candidates:
                src, ms = self.methods(p)
                cls_name = recv if name != "<init>" else recv
                want = p.stem if name == "<init>" else name
                found = [m for m in ms if m.name == want and m.class_name.split(".")[0] == p.stem]
                if not found:
                    continue
                exact = [m for m in found if _arity(m.params) == argc]
                return p, (exact or found)[0], how
        return None, None, "unresolved"


def _arity(params: str) -> int:
    inner = params.strip()[1:-1].strip()
    if not inner:
        return 0
    depth, n = 0, 1
    for ch in inner:
        if ch == "<":
            depth += 1
        elif ch == ">":
            depth -= 1
        elif ch == "," and depth == 0:
            n += 1
    return n


TYPE_AWARE = os.environ.get("GO_TYPE_AWARE", "1") == "1"  # S3; set 0 to reproduce v1 exactly
MUTANTS_PER_METHOD = int(os.environ.get("GO_MUTANTS", "6"))  # 0 disables the B3 mutation stage


def mutation_stage(instances, src_root: Path, test_root: Path, work: Path, runtime: Path, tests_arg, bid, log):
    """B3 evidence: per-oracle mutation score on the implementation under test (buggy).
    Uses only the buggy version; ms(a) = |{m : outcome(a, m) = F}| / |non-stillborn m|."""
    from goanalyzer.mutation import mutants
    by_method = {}
    for i in instances:
        by_method.setdefault((i["focal"]["file"], i["focal"]["start_line"], i["focal"]["end_line"]), []).append(i)
    ov_tests = work / "overlay_p2_buggy"
    mlog = []
    for (rel, sl, el), insts in by_method.items():
        fsrc = (src_root / rel).read_text(errors="replace")
        kills = {i["instance_id"]: 0 for i in insts}
        valid = 0
        for op, desc, msrc in mutants(fsrc, sl, el, MUTANTS_PER_METHOD, seed=bid):
            if valid >= MUTANTS_PER_METHOD:
                break
            mdir = work / "overlay_mut"
            if mdir.exists():
                shutil.rmtree(mdir)
            shutil.copytree(ov_tests, mdir)
            (mdir / rel).parent.mkdir(parents=True, exist_ok=True)
            (mdir / rel).write_text(msrc)
            files = [p for p in mdir.rglob("*Test*.java")]
            cr = ex.compile_tests(files + [mdir / rel], [mdir, test_root, src_root], work / "cls_mut", runtime)
            if cr.returncode != 0:
                mlog.append({"method": rel, "mutant": desc, "op": op, "status": "stillborn"})
                continue
            recs, pr = ex.run_tests(work / "cls_mut", runtime, tests_arg, work / "mut.jsonl", timeout=60)
            outc = {}
            for r in recs:
                cls = r["test"].split("::")[0]
                for aid, lst in r["asserts"].items():
                    outc[f"{cls}::{aid}"] = agg_outcome([tuple(x) for x in lst])
            valid += 1
            killed_here = 0
            for i in insts:
                o = outc.get(f"{i['test_class']}::{i['assert_id']}", "E" if pr.timed_out else "N")
                if o in ("F", "E", "N"):  # assertion violated, crashed or not reached under the mutant
                    kills[i["instance_id"]] += 1
                    killed_here += 1
            mlog.append({"method": rel, "mutant": desc, "op": op, "status": "run", "oracles_killing": killed_here})
        for i in insts:
            i["mutation_score"] = kills[i["instance_id"]] / valid if valid else None
            i["n_mutants"] = valid
    log["mutation_log"] = mlog


def helper_methods(src: str, trig_methods: set[str]) -> set[str]:
    """Non-test helper methods of the test class called directly by trigger methods
    (assertions are often factored into helpers, e.g. Lang-9's validate...)."""
    ms = list(iter_methods(parse(src)))
    names = {m.name for m in ms if "." not in m.class_name}
    helpers = set()
    for m in ms:
        if m.name not in trig_methods:
            continue
        for n in walk(m.node):
            if n.type == "method_invocation":
                obj = n.child_by_field_name("object")
                nm = text(n.child_by_field_name("name"))
                if (obj is None or text(obj) == "this") and nm in names and nm not in trig_methods \
                        and not nm.startswith("test"):
                    helpers.add(nm)
    return helpers


def agg_outcome(lst) -> str:
    if not lst:
        return "N"  # not reached
    os_ = {x[0] for x in lst}
    if "E" in os_:
        return "E"
    return "F" if "F" in os_ else "P"


def process_bug(project: str, bid: int, rev_b: str, rev_f: str, work_root: Path, rng_seed: int = 7) -> dict:
    t0 = time.time()
    log = {"project": project, "bug": bid, "status": "started"}
    work = work_root / f"{project}-{bid}"
    fixed, buggy = work / "fixed", work / "buggy"
    repo = REPOS[project]
    materialise(repo, rev_f, fixed)
    if buggy.exists():
        shutil.rmtree(buggy)
    shutil.copytree(fixed, buggy)
    patch = D4J / project / "patches" / f"{bid}.src.patch"
    r = sh(f"patch -p1 -s --no-backup-if-mismatch -d {buggy} < {patch}")
    if r.returncode != 0:
        log.update(status="excluded", reason="src.patch does not apply", detail=r.stdout[-500:])
        return log
    src_dir, test_dir = layout(project, rev_f, rev_b)
    trig = trigger_tests(project, bid)
    runtime = ex.runtime_classes(work_root)
    classes = sorted({c for c, _ in trig})
    tests_arg = [f"{c}::{m}" for c, m in trig]

    # ---- 1. developer regression tests, plain, repeated
    plain = {}
    for ver, d in (("buggy", buggy), ("fixed", fixed)):
        files = [d / test_dir / (c.replace(".", "/") + ".java") for c in classes]
        if not all(f.exists() for f in files):
            log.update(status="excluded", reason="trigger test file missing")
            return log
        cr = ex.compile_tests(files, [d / test_dir, d / src_dir], work / f"cls_plain_{ver}", runtime)
        if cr.returncode != 0:
            log.update(status="excluded", reason=f"compilation failed ({ver})", detail=cr.stderr[-1500:])
            return log
        runs = []
        for k in range(2):
            recs, pr = ex.run_tests(work / f"cls_plain_{ver}", runtime, tests_arg, work / f"plain_{ver}_{k}.jsonl")
            runs.append({r["test"]: r["status"] for r in recs})
        plain[ver] = runs
    ok = True
    for t in tests_arg:
        b = [run_.get(t, "MISSING") for run_ in plain["buggy"]]
        f = [run_.get(t, "MISSING") for run_ in plain["fixed"]]
        if not (all(x.startswith(("FAIL", "ERROR")) for x in b) and all(x == "PASS" for x in f)):
            ok = False
    log["developer_tests"] = plain
    if not ok:
        log.update(status="excluded", reason="trigger tests not reproduced (fail-on-buggy & pass-on-fixed, x2)")
        return log

    # ---- 2. assertions + phase-1 instrumentation (observe on buggy)
    dev_by_class = {}
    for c in classes:
        meths = {m for cc, m in trig if cc == c}
        src = (fixed / test_dir / (c.replace(".", "/") + ".java")).read_text(errors="replace")
        meths |= helper_methods(src, meths)
        dev_by_class[c] = (src, extract_assertions(src, c, meths))
    n_dev = sum(len(v[1]) for v in dev_by_class.values())
    if n_dev == 0:
        log.update(status="excluded", reason="no assertion statements in trigger methods (expected-exception oracles only)")
        return log

    def compile_instr(ver_dir: Path, tag: str, variants_by_class: dict) -> bool:
        ov = work / f"overlay_{tag}"
        if ov.exists():
            shutil.rmtree(ov)
        files = []
        for c, (src, dev) in dev_by_class.items():
            p = ov / (c.replace(".", "/") + ".java")
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(instrument(src, dev, variants_by_class.get(c, [])))
            files.append(p)
        cr = ex.compile_tests(files, [ov, ver_dir / test_dir, ver_dir / src_dir], work / f"cls_{tag}", runtime)
        if cr.returncode != 0:
            log.setdefault("compile_errors", {})[tag] = cr.stderr[-1500:]
            return False
        return True

    if not compile_instr(buggy, "p1_buggy", {}):
        log.update(status="excluded", reason="instrumented compilation failed")
        return log
    observed: dict[str, tuple[str, str]] = {}
    coverage: dict[str, dict] = {}
    for t in tests_arg:
        exec_f = work / f"jacoco_{t.split('::')[1]}.exec"
        recs, _ = ex.run_tests(work / "cls_p1_buggy", runtime, [t], work / "p1.jsonl", jacoco_exec=exec_f)
        for r in recs:
            for aid, lst in r["asserts"].items():
                observed[f"{r['test'].split('::')[0]}::{aid}"] = (agg_outcome([tuple(x) for x in lst]),
                                                                    next((x[1] for x in lst if x[0] == "F"), ""))
        if exec_f.exists():
            coverage[t] = ex.jacoco_lines(exec_f, work / "cls_p1_buggy", buggy / src_dir, work)

    # ---- 3. variants, phase 2 (buggy x2, fixed x2)
    rng = random.Random(rng_seed * 1000 + bid)
    variants_by_class = {}
    for c, (src, dev) in dev_by_class.items():
        obs = {a.id: observed.get(f"{c}::{a.id}", ("", "")) for a in dev}
        variants_by_class[c] = make_variants(dev, obs, rng)
    p2 = {}
    for ver, d in (("buggy", buggy), ("fixed", fixed)):
        if not compile_instr(d, f"p2_{ver}", variants_by_class):
            log.update(status="excluded", reason=f"variant compilation failed ({ver})")
            return log
        runs = []
        for k in range(2):
            recs, _ = ex.run_tests(work / f"cls_p2_{ver}", runtime, tests_arg, work / f"p2_{ver}_{k}.jsonl")
            agg = {}
            for r in recs:
                cls = r["test"].split("::")[0]
                for aid, lst in r["asserts"].items():
                    agg[f"{cls}::{aid}"] = (agg_outcome([tuple(x) for x in lst]),
                                            next((x[1] for x in lst if x[0] == "F"), ""))
            runs.append(agg)
        p2[ver] = runs

    # ---- 4. evidence for each oracle (from the buggy version only)
    index = SourceIndex(buggy / src_dir)
    instances = []
    excluded = {"flaky": 0, "error": 0, "not_reached": 0, "side_effect_mismatch": 0, "unresolved_focal": 0}
    for c, (src, dev) in dev_by_class.items():
        focal_guess = c.split(".")[-1].removesuffix("Test")
        allv = [(a, None) for a in dev] + [(v, s) for v, s in variants_by_class[c]]
        for a, _stmt in allv:
            key = f"{c}::{a.id}"
            b = [run_.get(key, ("N", ""))[0] for run_ in p2["buggy"]]
            f = [run_.get(key, ("N", ""))[0] for run_ in p2["fixed"]]
            if "E" in f:  # an oracle that errors on the reference cannot be labelled
                excluded["error"] += 1
                continue
            if "N" in b + f:
                excluded["not_reached"] += 1
                continue
            if len(set(b)) > 1 or len(set(f)) > 1:
                excluded["flaky"] += 1
                continue
            if a.variant == "dev" and observed.get(key, ("?",))[0] not in ("?", b[0], "N"):
                excluded["side_effect_mismatch"] += 1
                continue
            path, m, how = index.resolve(a.qualified_calls, focal_guess)
            if m is None and TYPE_AWARE:  # S3 fallback: v1-resolved oracles keep their focal method
                path, m, how = TypeAwareResolver(index).resolve(a.actual, src, a.test_method, a.stmt_start)
            if m is None:
                excluded["unresolved_focal"] += 1
                continue
            cfg = build_cfg(m.node, m.signature)
            rel = str(path.relative_to(buggy / src_dir))
            cov = coverage.get(f"{c}::{a.test_method}", {}).get(rel, {})
            mlines = {ln: v for ln, v in cov.items() if m.start_line <= ln <= m.end_line}
            msrc, _ = index.methods(path)
            method_src = "\n".join(msrc.splitlines()[m.start_line - 1:m.end_line])
            instances.append({
                "instance_id": f"{project}-{bid}:{c.split('.')[-1]}:{a.id}",
                "project": project, "bug": f"{project}-{bid}", "bug_num": bid,
                "test_class": c, "test_method": a.test_method, "assert_id": a.id,
                "variant": a.variant, "parent": a.parent or a.id,
                "assert_kind": a.kind, "assert_text": a.text, "expected": a.expected, "actual": a.actual,
                "message": a.message, "traced_from": a.traced_from,
                "focal": {"file": rel, "class": m.class_name, "method": m.name, "signature": m.signature,
                          "start_line": m.start_line, "end_line": m.end_line, "resolution": how},
                "requirement": m.javadoc,
                "method_source": method_src,
                "cfg": cfg.to_dict(),
                "coverage": {str(k): v for k, v in mlines.items()},
                "exec_buggy": b[0],          # permitted evidence: outcome on implementation under test
                # ---------------- ground truth (never used as features) ----------------
                "label_exec_fixed": f[0],
                "label": "VALID" if f[0] == "P" else "INVALID",
                "label_cell": ("F" if b[0] == "E" else b[0]) + f[0],   # PP / FP / PF / FF (differential outcome)
            })
    if MUTANTS_PER_METHOD > 0 and instances:
        mutation_stage(instances, buggy / src_dir, buggy / test_dir, work, runtime, tests_arg, bid, log)
    log.update(status="ok", n_instances=len(instances), n_dev_assertions=n_dev, excluded_oracles=excluded,
               seconds=round(time.time() - t0, 1))
    log["instances"] = instances
    return log


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default="Lang")
    ap.add_argument("--bugs", default="all", help="comma list or 'all'")
    ap.add_argument("--work", default="/tmp/go-work")
    ap.add_argument("--out", default=str(ROOT / "datasets/processed"))
    args = ap.parse_args()
    rows = list(csv.DictReader(open(D4J / args.project / "active-bugs.csv")))
    sel = None if args.bugs == "all" else {int(x) for x in args.bugs.split(",")}
    out_dir = Path(args.out) / args.project.lower()
    out_dir.mkdir(parents=True, exist_ok=True)
    work_root = Path(args.work)
    work_root.mkdir(parents=True, exist_ok=True)
    import time as _t
    t_start, budget = _t.time(), float(os.environ.get("GO_BUDGET_MIN", "0")) * 60
    for r in rows:
        bid = int(r["bug.id"])
        if sel and bid not in sel:
            continue
        if budget and _t.time() - t_start > budget:   # pre-registered wall-clock budget: remaining bugs not attempted
            (out_dir / f"{args.project}-{bid}.not_attempted").write_text("wall-clock budget exhausted\n")
            continue
        dst = out_dir / f"{args.project}-{bid}.json"
        if dst.exists():
            continue
        try:
            log = process_bug(args.project, bid, r["revision.id.buggy"], r["revision.id.fixed"], work_root)
        except Exception as e:  # keep negative results
            log = {"project": args.project, "bug": bid, "status": "excluded", "reason": f"pipeline error: {e!r}"}
        log["report_id"] = r.get("report.id")
        log["report_url"] = r.get("report.url")
        log["revision_buggy"] = r["revision.id.buggy"]
        log["revision_fixed"] = r["revision.id.fixed"]
        dst.write_text(json.dumps(log, indent=1))
        print(f"{args.project}-{bid}: {log['status']} {log.get('reason', '')} n={log.get('n_instances', 0)}", flush=True)
        shutil.rmtree(work_root / f"{args.project}-{bid}", ignore_errors=True)


if __name__ == "__main__":
    main()
