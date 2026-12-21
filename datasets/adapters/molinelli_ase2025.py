#!/usr/bin/env python3
"""Schema adapter: Molinelli et al. (ASE 2025) oracle dataset -> GraphOracle-AI instances.

Source: https://github.com/darthdaver/llm-prompts-empirical-study (resources/dataset.zip),
13,602 developer assertion oracles mined from open-source Java projects created after the
training cut-off of the LLMs studied in that paper.

Source schema (per file: list of test-class records)
  junitVersion, testClass{...}, focalClass{identifier, methods[{identifier, signature,
  javadoc, body, ...}]}, datapoints[{testPrefix{identifier, body (with a mask), invokedMethods[
  {identifier, signature, javadoc, body}]}, target: "<assertion>;"}]

Target schema: decision-engine/goengine/schemas/verification_input.schema.json

Mapping
  assert_text/kind/expected/actual  <- parse(target) with the same tree-sitter extractor
  focal method                     <- first invocation of the actual expression (traced
                                      through the prefix for identifiers) resolved against
                                      testPrefix.invokedMethods, then focalClass.methods
  requirement R                    <- Javadoc of the focal method
  CFG G                            <- tree-sitter CFG of the focal method body
  coverage / exec_buggy            <- UNAVAILABLE (projects are not built here): the channel
                                      is marked missing ("exec_buggy": "NA"), so only static
                                      views (S_static*) and rules (B4) are applicable
Labels (by construction, no execution needed)
  dev  : the developer oracle, VALID (it passes on the released code by mining construction)
  flip : logical negation of a VALID unary oracle (assertTrue<->assertFalse, Null<->NotNull)
         -> INVALID, because the developer oracle holds;
  swap : expected value replaced by another same-kind literal used as expected value in the
         same project -> INVALID unless both literals denote the same value (identical
         literals are skipped). Semantic equivalence of distinct literals (e.g. 1.0 vs 1.00)
         is a residual labelling risk reported in the threats to validity.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "java-analyzer")]
from goanalyzer.cfg import build_cfg  # noqa: E402
from goanalyzer.instrument import extract_assertions, literal_kind  # noqa: E402
from goanalyzer.parse import clean_javadoc, iter_methods, parse  # noqa: E402


def _method_node(body: str, cls: str = "X"):
    src = f"class {cls} {{\n{body}\n}}"
    ms = list(iter_methods(parse(src)))
    return (ms[0], src) if ms else (None, src)


def _arity(sig: str) -> int:
    inner = sig[sig.find("(") + 1: sig.rfind(")")].strip()
    if not inner:
        return 0
    depth, n = 0, 1
    for ch in inner:
        depth += ch == "<"
        depth -= ch == ">"
        n += ch == "," and depth == 0
    return n


def adapt_datapoint(rec: dict, dp: dict):
    prefix = dp["testPrefix"]
    target = json.loads(dp["target"]) if dp["target"].startswith('"') else dp["target"]
    body = prefix["body"].replace("/*<MASK_PLACEHOLDER>*/", target)
    mname = prefix["identifier"]
    src = f"class T {{\n@Test\n{body}\n}}"
    asserts = extract_assertions(src, rec["testClass"]["identifier"], {mname})
    if len(asserts) != 1:
        return None
    a = asserts[0]
    cands = []
    for q in a.qualified_calls:
        name, _, argc = q.rpartition("/")
        cands.append((name.rpartition(".")[2], int(argc)))
    pool = [(m, "invokedMethods") for m in prefix.get("invokedMethods") or []] + \
           [(m, "focalClass") for m in rec["focalClass"].get("methods") or []] + \
           [(m, "focalClass") for m in rec["focalClass"].get("constructors") or []]
    focal = how = None
    for nm, argc in cands:
        if nm == "<init>":
            continue
        hits = [(m, h) for m, h in pool if m.get("identifier") == nm and m.get("body")]
        exact = [(m, h) for m, h in hits if _arity(m.get("signature", "")) == argc]
        if hits:
            focal, how = (exact or hits)[0]
            break
    if focal is None:
        return None
    node, _ = _method_node(focal["body"])
    if node is None:
        return None
    cfg = build_cfg(node.node, focal.get("signature", focal["identifier"]))
    # line numbers of the reconstructed snippet start at 2 (line 1 = synthetic class header)
    return {
        "test_class": rec["testClass"]["packageIdentifier"] + "." + rec["testClass"]["identifier"],
        "test_method": mname, "assert_id": a.id, "assert_kind": a.kind, "assert_text": a.text,
        "expected": a.expected, "actual": a.actual, "message": a.message, "traced_from": a.traced_from,
        "qualifier": a.qualifier, "focal": {"file": rec["focalClass"].get("filePath", "").split("/src/main/java/")[-1],
                                            "class": rec["focalClass"]["identifier"], "method": focal["identifier"],
                                            "signature": focal.get("signature", ""), "start_line": 2,
                                            "end_line": 1 + focal["body"].count("\n") + 1, "resolution": how},
        "requirement": clean_javadoc(focal.get("javadoc") or ""), "method_source": focal["body"],
        "cfg": cfg.to_dict(), "coverage": {}, "exec_buggy": "NA",
    }


def variants(inst: dict, pool_by_kind: dict, rng: random.Random):
    out = []
    k = inst["assert_kind"]
    call = inst["qualifier"] if inst["qualifier"] else ""
    if k in ("assertTrue", "assertFalse", "assertNull", "assertNotNull"):
        other = {"assertTrue": "assertFalse", "assertFalse": "assertTrue", "assertNull": "assertNotNull",
                 "assertNotNull": "assertNull"}[k]
        args = ([inst["message"]] if inst["message"] else []) + [inst["actual"]]
        out.append(("flip", other, "", f"{call}{other}({', '.join(args)});"))
    elif k == "assertEquals" and inst["expected"]:
        lk = literal_kind(inst["expected"])
        pool = [x for x in pool_by_kind.get(lk, []) if x != inst["expected"].strip()] if lk else []
        if pool:
            new = rng.choice(sorted(set(pool)))
            args = ([inst["message"]] if inst["message"] else []) + [new, inst["actual"]]
            out.append(("swap", k, new, f"{call}{k}({', '.join(args)});"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default="/tmp/mol/resources/dataset.zip")
    ap.add_argument("--out", default=str(ROOT / "datasets/processed/external_molinelli"))
    ap.add_argument("--max-per-project", type=int, default=40)
    ap.add_argument("--seed", type=int, default=20261221)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    zf = zipfile.ZipFile(args.zip)
    by_project = defaultdict(list)
    for name in zf.namelist():
        if name.endswith(".json"):
            by_project[name.split("/")[1]].append(name)
    stats = defaultdict(int)
    for pid, files in sorted(by_project.items()):
        dev = []
        for f in files:
            for rec in json.loads(zf.read(f)):
                for dp in rec["datapoints"]:
                    stats["datapoints"] += 1
                    try:
                        inst = adapt_datapoint(rec, dp)
                    except Exception:
                        inst = None
                    if inst is None:
                        stats["unmapped"] += 1
                        continue
                    dev.append(inst)
        rng.shuffle(dev)
        dev = dev[: args.max_per_project]
        pool = defaultdict(list)
        for d in dev:
            lk = literal_kind(d["expected"]) if d["expected"] else None
            if lk in ("str", "int", "char", "float"):
                pool[lk].append(d["expected"].strip())
        insts = []
        for j, d in enumerate(dev):
            base = f"MOL-{pid}:{d['test_method']}:{j}"
            insts.append({**d, "instance_id": base, "project": "Molinelli2025", "bug": f"MOL-{pid}", "bug_num": int(pid),
                          "variant": "dev", "parent": base, "label": "VALID", "label_cell": "?P", "label_exec_fixed": "P"})
            for vk, kind, exp, stmt in variants(d, pool, rng):
                insts.append({**d, "instance_id": f"{base}#{vk}", "project": "Molinelli2025", "bug": f"MOL-{pid}",
                              "bug_num": int(pid), "assert_kind": kind, "assert_text": stmt, "expected": exp,
                              "variant": vk, "parent": base, "label": "INVALID", "label_cell": "?F", "label_exec_fixed": "F"})
        stats["instances"] += len(insts)
        stats["projects"] += 1 if insts else 0
        (out / f"MOL-{pid}.json").write_text(json.dumps({"project": "Molinelli2025", "bug": int(pid), "status": "ok" if insts else "excluded",
                                                        "reason": None if insts else "no mappable oracle",
                                                        "n_instances": len(insts), "instances": insts,
                                                        "source": "github.com/darthdaver/llm-prompts-empirical-study"}))
    (out / "_adapter_stats.json").write_text(json.dumps(stats, indent=1))
    print(dict(stats))


if __name__ == "__main__":
    main()
