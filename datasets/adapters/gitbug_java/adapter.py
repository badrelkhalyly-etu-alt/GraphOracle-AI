#!/usr/bin/env python3
"""GitBug-Java -> GraphOracle-AI canonical schema (population E1: executed developer oracles, 2023 bugs).

Source: GitBug-Java (Silva et al., MSR 2024; MIT licence), https://github.com/gitbugactions/gitbug-java.
For every pre-registered bug (sample_E1.json):
  1. sparse, shallow fetch of the *buggy* commit (``previous_commit_hash``) from GitHub, *.java files only;
  2. apply the benchmark's ``test_patch`` (the developer tests that accompany the fix);
  3. keep test methods that the benchmark's recorded runs report as failing on run 1 (buggy + tests) and
     passing on run 2 (fixed + tests): "bug-revealing" methods; plus, for contrast, methods of the same patched
     test classes recorded as passing on both runs ("non-revealing");
  4. extract every assertion statement, resolve its focal method on the buggy source, build the CFG and the
     assertion-relevant slice (no coverage: nothing is executed here).

Execution evidence and its granularity (never mixed):
  * ``method_outcome_buggy`` / ``method_outcome_fixed``: test-METHOD-level results recorded by the benchmark
    authors (GitHub Actions runs) — provenance ``gitbug-java:actions_runs[1|2]``.
  * ``exec_buggy`` (assertion level, the field the models consume) is derived only where a deterministic,
    documented rule allows it; otherwise it is ``NA``:
      - method passed on buggy                       -> every assertion of the method: "P" (rule R-pass;
        caveat: an assertion that is never reached cannot be distinguished; flagged by ``reach_uncertain``)
      - method failed and the recorded failure message identifies exactly one assertion of the method
        (expected/actual literal match)               -> that assertion "F" (rule R-msg); assertions before it in
        straight-line code "P" (rule R-prefix); after it "NA" (not reached)
      - otherwise (error, ambiguous or opaque message)  -> all "NA" with ``exec_provenance = "method-level-only"``.
  * ``label``: VALID for every assertion of a method that passes on the fixed version (developer oracle that
    holds on the reference implementation). Assertions of methods that do not pass on the fixed version are
    excluded. No INVALID label exists in E1: FAR cannot be estimated on E1.
"""
import argparse
import os
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "java-analyzer"), str(ROOT / "experiments")]
from goanalyzer.instrument import extract_assertions, Assertion, _calls, _trace_identifier  # noqa: E402
from goanalyzer.parse import walk, text  # noqa: E402
from goanalyzer.cfg import build_cfg  # noqa: E402
from goanalyzer.resolve import TypeAwareResolver  # noqa: E402
from goanalyzer.parse import parse, iter_methods, package_of  # noqa: E402
from build_dataset import SourceIndex  # noqa: E402

HERE = Path(__file__).resolve().parent


def sh(cmd, cwd=None, timeout=600):
    return subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=timeout)


def results(run):
    out = {}
    for job in run or []:
        for t in job["tests"]:
            r = t["results"][0] if t["results"] else {"result": None, "message": "", "type": ""}
            out[(t["classname"], t["name"])] = r
    return out


def fetch(repo_url, sha, dst: Path):
    if (dst / ".fetched").exists():
        return True, "cached"
    dst.mkdir(parents=True, exist_ok=True)
    cmds = ["git init -q", f"git remote add origin {repo_url}", "git config core.sparseCheckout true",
            "git sparse-checkout set --no-cone '*.java'",
            f"git fetch -q --depth 1 --filter=blob:none origin {sha}", "git checkout -q FETCH_HEAD"]
    for c in cmds:
        r = sh(c, cwd=dst, timeout=900)
        if r.returncode != 0 and not c.startswith("git remote"):
            return False, f"{c}: {r.stderr[-300:]}"
    (dst / ".fetched").write_text(sha)
    return True, "fetched"


def test_name_key(name: str) -> str:
    """Recorded names may be 'm()', 'm[1]', 'm(String)[2]' or display names; normalise to the Java identifier."""
    return re.split(r"[\[(]", name, maxsplit=1)[0].strip()


LIT = re.compile(r'expected:\s*<(.*?)>\s*but was:\s*<(.*?)>', re.S)


def norm_lit(s: str) -> str:
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] == '"':
        s = s[1:-1]
    s = re.sub(r"[LlFfDd]$", "", s) if re.fullmatch(r"-?[\d.]+[LlFfDd]", s or "") else s
    return s


def locate_failing(asserts, message: str):
    """Index of the single assertion whose expected literal matches the recorded 'expected' value, else None."""
    m = LIT.search(message or "")
    if not m:
        return None, "no expected/actual in message"
    exp = norm_lit(m.group(1))
    hits = [k for k, a in enumerate(asserts) if a.expected is not None and norm_lit(a.expected) == exp]
    if len(hits) == 1:
        return hits[0], "unique expected-literal match"
    return None, f"{len(hits)} expected-literal matches"


ASSERTJ = {"isEqualTo": "assertEquals", "isNotEqualTo": "assertNotEquals", "isTrue": "assertTrue",
           "isFalse": "assertFalse", "isNull": "assertNull", "isNotNull": "assertNotNull", "isSameAs": "assertSame"}
JUNIT5_QUAL = ("Assertions.", "org.junit.jupiter.api.Assertions.")


def extract_all(src: str, fqn: str, mname: str):
    """JUnit 4/5 assertions (existing extractor, plus the JUnit 5 'Assertions.' qualifier) and AssertJ
    `assertThat(actual).<m>(expected)` single-step chains, normalised to the canonical kinds (style recorded)."""
    out = [a for a in extract_assertions(src, fqn, {mname}) if a.test_method == mname]
    for a in out:
        a.style = "junit"
    tree = parse(src)
    meth = [m for m in iter_methods(tree) if m.name == mname and "." not in m.class_name]
    if not meth:
        return out
    m = meth[0]
    extra = []
    for n in walk(m.node):
        if n.type != "expression_statement" or not n.named_children:
            continue
        call = n.named_children[0]
        if call.type != "method_invocation":
            continue
        name = text(call.child_by_field_name("name"))
        obj = call.child_by_field_name("object")
        args = [x for x in call.child_by_field_name("arguments").named_children]
        # JUnit 5 qualified assertions not accepted by the v1 extractor
        if obj is not None and text(obj) + "." in JUNIT5_QUAL and name.startswith("assert") and len(args) >= 1:
            continue  # handled below by re-running the extractor on a de-qualified copy
        # AssertJ: assertThat(x).m(y) or assertThat(x).as(..).m(y)
        chain = []
        cur = call
        while cur is not None and cur.type == "method_invocation":
            chain.append(cur)
            cur = cur.child_by_field_name("object")
        root = chain[-1]
        if text(root.child_by_field_name("name")) != "assertThat" or len(chain) < 2:
            continue
        steps = [text(c.child_by_field_name("name")) for c in reversed(chain[:-1])]
        steps = [s for s in steps if s not in ("as", "describedAs", "withFailMessage")]
        if len(steps) != 1:
            continue
        rargs = root.child_by_field_name("arguments").named_children
        if len(rargs) != 1:
            continue
        act_node = rargs[0]
        last_args = chain[0].child_by_field_name("arguments").named_children
        kind = ASSERTJ.get(steps[0], f"assertThat.{steps[0]}")
        exp = text(last_args[0]) if last_args else ""
        names, qual = _calls(act_node)
        a = Assertion(id="", test_class=fqn, test_method=mname, line=n.start_point[0] + 1, kind=kind, text=text(n),
                      message="", expected=exp, actual=text(act_node), delta="", invocations=names,
                      qualified_calls=qual, traced_from="", side_effect_risk=False,
                      stmt_start=n.start_byte, stmt_end=n.end_byte, qualifier="")
        a.style = "assertj"
        extra.append(a)
    # JUnit 5 'Assertions.assertX(...)': strip the qualifier in a copy and reuse the v1 extractor
    if any(q in src for q in JUNIT5_QUAL):
        src2 = src.replace("org.junit.jupiter.api.Assertions.assert", "assert").replace("Assertions.assert", "assert")
        if src2 != src:
            seen = {(a.line, a.kind) for a in out}
            for a in extract_assertions(src2, fqn, {mname}):
                if a.test_method == mname and (a.line, a.kind) not in seen:
                    a.style = "junit5-qualified"
                    extra.append(a)
    allv = sorted(out + extra, key=lambda a: a.line)
    for k, a in enumerate(allv, 1):
        a.id = f"{mname}@{k}"
    return allv


def straight_line(method_src: str) -> bool:
    return not re.search(r"\b(for|while|if|switch|try|forEach)\b|->", method_src)


def process(bug, work: Path, log_rows):
    t0 = time.time()
    repo, sha_fix, sha_bug = bug["repository"], bug["commit_hash"], bug["previous_commit_hash"]
    bid = f"{repo.replace('/', '__')}@{sha_fix[:8]}"
    rec = {"bug": bid, "repository": repo, "fixed_commit": sha_fix, "buggy_commit": sha_bug}
    d = work / bid
    ok, how = fetch(bug["clone_url"], sha_bug, d)
    if not ok:
        rec.update(status="excluded", reason="fetch failed", detail=how)
        log_rows.append(rec)
        return []
    (d / "test.patch").write_text(bug["test_patch"])
    sh("git reset -q --hard HEAD && git clean -fdq -e test.patch -e .fetched", cwd=d)  # idempotent re-runs
    r = sh("git apply --whitespace=nowarn --include='*.java' test.patch", cwd=d)
    if r.returncode != 0:
        r = sh("git apply --3way --whitespace=nowarn --include='*.java' test.patch", cwd=d)
    if r.returncode != 0:
        rec.update(status="excluded", reason="test_patch does not apply", detail=r.stderr[-300:])
        log_rows.append(rec)
        return []
    R1, R2 = results(bug["actions_runs"][1]), results(bug["actions_runs"][2])
    changed = sorted(set(re.findall(r"^\+\+\+ b/(\S+\.java)", bug["test_patch"], re.M)))
    index = SourceIndex(d)
    insts, excl = [], {"no_assertions": 0, "not_passing_on_fixed": 0, "unresolved_focal": 0, "no_recorded_result": 0}
    for rel in changed:
        p = d / rel
        if not p.exists():
            continue
        src = p.read_text(errors="replace")
        pkg = package_of(src)
        cls = p.stem
        fqn = f"{pkg}.{cls}" if pkg else cls
        meths = {m.name: m for m in iter_methods(parse(src))}
        recorded = {(c, test_name_key(n)): (n, R1.get((c, n)), R2.get((c, n))) for (c, n) in R2 if c == fqn}
        for (c, mname), (raw_name, r1, r2) in recorded.items():
            if mname not in meths:
                continue
            res1, res2 = (r1 or {}).get("result"), (r2 or {}).get("result")
            if res2 != "Passed":
                excl["not_passing_on_fixed"] += 1
                continue
            if res1 is None:
                excl["no_recorded_result"] += 1
                continue
            asserts = extract_all(src, fqn, mname)
            if not asserts:
                excl["no_assertions"] += 1
                continue
            msrc = src.splitlines()[meths[mname].start_line - 1:meths[mname].end_line]
            linear = straight_line("\n".join(msrc))
            revealing = res1 in ("Failure", "Error")
            fail_idx, why = (None, "method passed on buggy")
            if res1 == "Failure":
                fail_idx, why = locate_failing(asserts, (r1 or {}).get("message", ""))
            for k, a in enumerate(asserts):
                if res1 == "Passed":
                    eb, prov = "P", "R-pass (method passed on buggy)"
                elif fail_idx is not None and k == fail_idx:
                    eb, prov = "F", "R-msg (recorded message matches this assertion only)"
                elif fail_idx is not None and k < fail_idx and linear:
                    eb, prov = "P", "R-prefix (straight-line code before the failing assertion)"
                else:
                    eb, prov = "NA", f"method-level-only ({res1}; {why})"
                focal_guess = cls.removesuffix("Test").removesuffix("Tests")
                path, m, how = index.resolve(a.qualified_calls, focal_guess)
                if m is None and os.environ.get("GO_TYPE_AWARE", "1") == "1":
                    path, m, how = TypeAwareResolver(index).resolve(a.actual, src, mname, a.stmt_start)
                if m is None:  # receiver is a local variable: trace it to its defining expression
                    idents = re.findall(r"\b([a-z][A-Za-z0-9_]*)\b", a.actual or "")
                    for ident in dict.fromkeys(idents):
                        rhs = _trace_identifier(meths[mname].node, ident, a.stmt_start)
                        if rhs is None:
                            continue
                        _, q2 = _calls(rhs)
                        path, m, how = index.resolve(q2, focal_guess)
                        if m is not None:
                            how = "traced-receiver:" + how
                            break
                if m is None:
                    excl["unresolved_focal"] += 1
                    continue
                cfg = build_cfg(m.node, m.signature)
                fsrc, _ = index.methods(path)
                insts.append({
                    "instance_id": f"GB:{bid}:{cls}:{a.id}", "project": repo, "bug": bid, "population": "E1",
                    "test_class": fqn, "test_method": mname, "test_method_recorded_name": raw_name,
                    "assert_id": a.id, "variant": "dev", "parent": a.id,
                    "assert_kind": a.kind, "assert_style": getattr(a, "style", "junit"), "assert_text": a.text, "expected": a.expected, "actual": a.actual,
                    "message": a.message, "traced_from": a.traced_from,
                    "focal": {"file": str(path.relative_to(d)), "class": m.class_name, "method": m.name,
                              "signature": m.signature, "start_line": m.start_line, "end_line": m.end_line,
                              "resolution": how},
                    "requirement": m.javadoc,
                    "method_source": "\n".join(fsrc.splitlines()[m.start_line - 1:m.end_line]),
                    "cfg": cfg.to_dict(), "coverage": {},
                    "exec_buggy": eb, "exec_granularity": "assertion" if eb != "NA" else "method-only",
                    "exec_provenance": prov, "reach_uncertain": bool(eb == "P" and not linear),
                    "method_outcome_buggy": res1, "method_outcome_fixed": res2,
                    "method_failure_type": (r1 or {}).get("type", ""),
                    "bug_revealing_method": revealing,
                    "evidence_provenance": "gitbug-java:actions_runs[1] (buggy+tests), actions_runs[2] (fixed+tests)",
                    # ---------------- ground truth (never used as features) ----------------
                    "label": "VALID", "label_provenance": "developer assertion in a method recorded as passing on fixed",
                    "label_exec_fixed": "P(method-level)",
                })
    rec.update(status="ok" if insts else "excluded", reason="" if insts else "no usable assertion",
               n_instances=len(insts), excluded=excl, seconds=round(time.time() - t0, 1),
               n_changed_test_files=len(changed))
    log_rows.append(rec)
    return insts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gitbug", default="/home/claude/third_party_dl/gitbug-java/data/bugs")
    ap.add_argument("--work", default="/home/claude/third_party_dl/gitbug_work")
    ap.add_argument("--out", default=str(ROOT / "datasets/processed/external_gitbug"))
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    sample = json.loads((HERE / "sample_E1.json").read_text())["sample"]
    want = {(s["repository"], s["commit_hash"]) for s in sample}
    bugs = []
    for f in sorted(Path(a.gitbug).glob("*.json")):
        for line in f.read_text().splitlines():
            b = json.loads(line)
            if (b["repository"], b["commit_hash"]) in want:
                bugs.append(b)
    bugs.sort(key=lambda b: [s["commit_hash"] for s in sample].index(b["commit_hash"]))
    if a.limit:
        bugs = bugs[:a.limit]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    log_rows = []
    for b in bugs:
        try:
            ins = process(b, Path(a.work), log_rows)
        except Exception as e:  # recorded, never silently dropped
            log_rows.append({"bug": b["repository"] + "@" + b["commit_hash"][:8], "status": "excluded",
                             "reason": f"adapter error: {type(e).__name__}: {e}"[:300]})
            ins = []
        if ins:
            (out / f"{ins[0]['bug']}.json").write_text(json.dumps({"bug": ins[0]["bug"], "instances": ins}, indent=1))
        print(log_rows[-1].get("bug"), log_rows[-1].get("status"), log_rows[-1].get("n_instances", 0), flush=True)
    (HERE / "inclusion_log.json").write_text(json.dumps(log_rows, indent=1))


if __name__ == "__main__":
    main()
