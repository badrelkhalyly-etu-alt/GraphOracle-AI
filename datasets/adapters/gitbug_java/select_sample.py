#!/usr/bin/env python3
"""Pre-registered sample of GitBug-Java bugs for the E1 external population (written BEFORE any bug is processed).

Eligible: bugs whose recorded benchmark runs contain >= 1 test method that fails (Failure/Error) in run 1
(buggy version + test patch) and passes in run 2 (fixed version + test patch).
Sampling: projects in random order (seed 20261221); round-robin, at most 2 bugs per project, until 60 bugs.
The stop rule is the fixed budget (60), never a result.
"""
import json
import random
import sys
from pathlib import Path

GB = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/home/claude/third_party_dl/gitbug-java/data/bugs")
OUT = Path(__file__).resolve().parent / "sample_E1.json"
BUDGET, PER_PROJECT, SEED = 60, 2, 20261221


def results(run):
    out = {}
    for job in run or []:
        for t in job["tests"]:
            r = t["results"][0]["result"] if t["results"] else None
            out[(t["classname"], t["name"])] = r
    return out


elig = {}
for f in sorted(GB.glob("*.json")):
    for line in f.read_text().splitlines():
        d = json.loads(line)
        R = [results(r) for r in d["actions_runs"]]
        rev = [k for k, v in R[1].items() if v in ("Failure", "Error") and R[2].get(k) == "Passed"]
        if rev:
            elig.setdefault(d["repository"], []).append(d["commit_hash"])
rng = random.Random(SEED)
projects = sorted(elig)
rng.shuffle(projects)
for p in projects:
    rng.shuffle(elig[p])
sample = []
for rnd in range(PER_PROJECT):
    for p in projects:
        if len(sample) < BUDGET and len(elig[p]) > rnd:
            sample.append({"repository": p, "commit_hash": elig[p][rnd]})
OUT.write_text(json.dumps({"seed": SEED, "budget": BUDGET, "per_project": PER_PROJECT,
                           "n_eligible_bugs": sum(map(len, elig.values())), "n_projects": len(elig),
                           "sample": sample}, indent=1))
print(len(sample), "bugs from", len({s["repository"] for s in sample}), "projects;",
      sum(map(len, elig.values())), "eligible")
