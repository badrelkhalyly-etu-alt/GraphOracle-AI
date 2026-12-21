#!/usr/bin/env python3
"""E4 — constructed challenge population derived from E1 (GitBug-Java). Kept SEPARATE from E1, never merged.

Pre-declared construction (seed 20261221): per project, up to 30 E1 assertions with a mutable expected value are sampled;
each contributes its original (VALID, executed provenance) and ONE constructed invalid variant:
  int literal        -> literal + 1                       (boundary / off-by-one)
  string literal     -> literal with one character appended (incorrect expected text)
  boolean assertion  -> assertTrue <-> assertFalse          (inverted condition)
  null assertion     -> assertNull <-> assertNotNull        (inverted nullness)
Labels of variants: INVALID by construction (deterministic assertion assumed), NOT executed -> exec_buggy = "NA"
for every E4 instance (originals included), so that execution evidence cannot reveal the construction.
"""
import json
import random
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "datasets/processed/external_gitbug"
OUT = ROOT / "datasets/processed/external_gitbug_e4"
PER_PROJECT, SEED = 30, 20261221
INT = re.compile(r"^-?\d+[lL]?$")
STR = re.compile(r'^"(\\.|[^"\\])*"$')


def mutate(i):
    k, e = i["assert_kind"], (i.get("expected") or "").strip()
    t = i["assert_text"]
    if k in ("assertEquals", "assertNotEquals") and INT.match(e):
        n = e.rstrip("lL")
        new = str(int(n) + 1) + e[len(n):]
        return new, t.replace(e, new, 1), "off-by-one"
    if k in ("assertEquals", "assertNotEquals") and STR.match(e):
        new = e[:-1] + 'x"'
        return new, t.replace(e, new, 1), "string-altered"
    swap = {"assertTrue": "assertFalse", "assertFalse": "assertTrue", "assertNull": "assertNotNull",
            "assertNotNull": "assertNull"}
    if k in swap and i.get("assert_style") != "assertj":
        return None, t.replace(k, swap[k], 1), "inverted-" + ("condition" if "True" in k or "False" in k else "nullness")
    return None


def main():
    insts = [x for f in sorted(SRC.glob("*.json")) for x in json.loads(f.read_text())["instances"]]
    byp = defaultdict(list)
    for i in insts:
        if mutate(i):
            byp[i["project"]].append(i)
    rng = random.Random(SEED)
    OUT.mkdir(parents=True, exist_ok=True)
    out, log = [], {}
    for p in sorted(byp):
        cand = sorted(byp[p], key=lambda x: x["instance_id"])
        rng.shuffle(cand)
        chosen = cand[:PER_PROJECT]
        log[p] = {"eligible": len(cand), "chosen": len(chosen)}
        for i in chosen:
            new_exp, new_text, how = mutate(i)
            orig = dict(i, population="E4", exec_buggy="NA", exec_granularity="withheld",
                        exec_provenance="withheld in E4 (originals and variants alike)", variant="dev",
                        instance_id=i["instance_id"].replace("GB:", "E4:", 1))
            var = dict(orig, instance_id=orig["instance_id"] + "~" + how, variant=how, parent=i["assert_id"],
                       assert_text=new_text, label="INVALID",
                       label_provenance=f"constructed ({how}) from an executed developer oracle; NOT executed",
                       label_exec_fixed="not executed")
            if new_exp is not None:
                var["expected"] = new_exp
            if how.startswith("inverted"):
                var["assert_kind"] = new_text.split("(")[0].split(".")[-1].strip()
            out += [orig, var]
    (OUT / "E4.json").write_text(json.dumps({"bug": "E4", "instances": out}, indent=1))
    (ROOT / "datasets/adapters/gitbug_java/e4_log.json").write_text(json.dumps(
        {"seed": SEED, "per_project": PER_PROJECT, "projects": log, "n_instances": len(out)}, indent=1))
    print(len(out), "E4 instances from", len(log), "projects")


if __name__ == "__main__":
    main()
