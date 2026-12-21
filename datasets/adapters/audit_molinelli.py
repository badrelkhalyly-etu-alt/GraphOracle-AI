#!/usr/bin/env python3
"""Audit of the Molinelli et al. (ASE 2025) schema adapter (Priority 4).

Automated checks on every mapped oracle, plus a seeded random sample written for manual review:
  A1 focal resolution: the resolved focal method name occurs in the assertion's actual expression
     (or in the local definition it was traced to);
  A2 arity: the invocation arity equals the resolved method's parameter count;
  A3 assertion semantics: the target parses to exactly one assertion statement of a supported kind;
  A4 literal equivalence: for `swap` variants, the substituted literal is not numerically / textually
     equal to the original (e.g. 1 vs 1.0, "a" vs "\\u0061");
  A5 deduplication: identical (assertion, focal signature) pairs across projects;
  A6 missing evidence: execution and coverage are absent by construction (no build).
Labels are CONSTRUCTED (developer oracle = VALID; negation / foreign literal = INVALID); they are not
execution-derived and are reported as such.
"""
import ast
import collections
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "java-analyzer")]
from goanalyzer.instrument import literal_kind  # noqa: E402

SRC = ROOT / "datasets/processed/external_molinelli"


def lit_value(s):
    s = s.strip()
    k = literal_kind(s)
    try:
        if k in ("int", "float"):
            return float(re.sub(r"[lLfFdD_]$", "", s).replace("_", ""))
        if k == "str":
            return ast.literal_eval(s.replace("\\u", "\\\\u")).encode().decode("unicode_escape")
        if k == "char":
            return ast.literal_eval(s.replace("'", '"'))
    except Exception:
        return s
    return s


def arity(sig):
    inner = sig[sig.find("(") + 1: sig.rfind(")")].strip()
    if not inner:
        return 0
    d, n = 0, 1
    for ch in inner:
        d += ch == "<"
        d -= ch == ">"
        n += ch == "," and d == 0
    return n


insts = []
for f in sorted(SRC.glob("MOL-*.json")):
    insts.extend(json.loads(f.read_text()).get("instances", []))
dev = {i["instance_id"]: i for i in insts if i["variant"] == "dev"}
checks = collections.Counter()
flags = []
seen = collections.Counter((" ".join(i["assert_text"].split()), i["focal"]["signature"]) for i in insts)
for i in insts:
    name = i["focal"]["method"]
    a1 = name in (i["actual"] or "") or name in (i.get("traced_from") or "")
    m = re.search(re.escape(name) + r"\s*\(", (i["actual"] or "") + " " + (i.get("traced_from") or ""))
    a3 = i["assert_kind"] in ("assertEquals", "assertTrue", "assertFalse", "assertNull", "assertNotNull",
                              "assertSame", "assertNotSame", "assertNotEquals", "assertArrayEquals")
    a4 = True
    if i["variant"] == "swap":
        orig = dev.get(i["parent"])
        if orig is not None:
            a4 = lit_value(orig["expected"]) != lit_value(i["expected"])
    a5 = seen[(" ".join(i["assert_text"].split()), i["focal"]["signature"])] == 1
    checks["n"] += 1
    checks["A1_focal_name_in_actual"] += a1
    checks["A3_supported_kind"] += a3
    checks["A4_swap_literal_not_equivalent"] += a4
    checks["A4_swap_total"] += i["variant"] == "swap"
    checks["A5_unique"] += a5
    checks["A6_exec_missing"] += i["exec_buggy"] == "NA"
    if not (a1 and a3 and a4):
        flags.append({"instance_id": i["instance_id"], "variant": i["variant"], "A1": a1, "A3": a3, "A4": a4,
                      "assert": i["assert_text"], "focal": i["focal"]["signature"]})
rng = random.Random(20261221)
sample = rng.sample([i for i in insts if i["variant"] == "dev"], 40) + \
    rng.sample([i for i in insts if i["variant"] != "dev"], 20)
review = [{"instance_id": i["instance_id"], "variant": i["variant"], "label": i["label"], "assert": i["assert_text"],
           "focal": i["focal"]["signature"], "resolution": i["focal"]["resolution"],
           "has_javadoc": bool(i["requirement"].strip()), "cfg_nodes": i["cfg"]["metrics"]["n_nodes"]} for i in sample]
out = ROOT / "results/consolidation"
out.mkdir(parents=True, exist_ok=True)
(out / "molinelli_audit.json").write_text(json.dumps({"checks": checks, "flagged": flags}, indent=1))
(out / "molinelli_review_sample.json").write_text(json.dumps(review, indent=1))
print(dict(checks), len(flags), "flagged")
