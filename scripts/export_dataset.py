#!/usr/bin/env python3
"""Flat, analysis-friendly exports of the datasets (third deliverable / dataset release).

datasets/release/GO-D4J-lang.jsonl        one oracle per line (evidence + ground truth)
datasets/release/GO-D4J-math.jsonl
datasets/release/GO-LLM-lang.jsonl        LLM-generated test oracles (external evaluation corpus E3)
(The Molinelli et al. external dataset is NOT redistributed: its repository has no license.
 Rebuild it locally with scripts/fetch_third_party.sh + datasets/adapters/molinelli_ase2025.py;
 datasets/manifests/molinelli_instance_ids.csv lists the instance identifiers used in the paper.)
datasets/release/oracles.csv              tabular view without CFG/source bodies
datasets/manifests/bugs.csv               bug inclusion log with revisions and reasons
"""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REL = ROOT / "datasets/release"
REL.mkdir(parents=True, exist_ok=True)
rows, bugs = [], []
for name, sub in (("GO-D4J-lang", "lang"), ("GO-D4J-math", "math"), ("GO-LLM-lang", "llm_lang")):
    if not (ROOT / "datasets/processed" / sub).exists():
        continue
    out = (REL / f"{name}.jsonl").open("w")
    for f in sorted((ROOT / "datasets/processed" / sub).glob("*.json")):
        d = json.loads(f.read_text())
        bugs.append({"dataset": name, "bug": f.stem, "status": d.get("status"), "reason": d.get("reason"),
                     "n_oracles": d.get("n_instances", 0), "revision_buggy": d.get("revision_buggy"),
                     "revision_fixed": d.get("revision_fixed"), "report": d.get("report_url")})
        for i in d.get("instances", []):
            out.write(json.dumps(i) + "\n")
            rows.append({"dataset": name, "instance_id": i["instance_id"], "bug": i["bug"], "test_class": i["test_class"],
                         "test_method": i["test_method"], "assert_kind": i["assert_kind"], "assert_text": i["assert_text"],
                         "focal_signature": i["focal"]["signature"], "has_requirement": bool(i["requirement"].strip()),
                         "cfg_nodes": i["cfg"]["metrics"]["n_nodes"], "cyclomatic": i["cfg"]["metrics"]["cyclomatic_decisions"],
                         "exec_on_code_under_test": i["exec_buggy"], "mutation_score": i.get("mutation_score"),
                         "origin": i["variant"], "differential_cell": i["label_cell"], "label": i["label"]})
    out.close()
with (REL / "oracles.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
with (ROOT / "datasets/manifests/bugs.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(bugs[0]))
    w.writeheader()
    w.writerows(bugs)
sha = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(REL.glob("*")) if p.name != "SHA256SUMS"}
(REL / "SHA256SUMS").write_text("".join(f"{h}  {n}\n" for n, h in sha.items()))
print(len(rows), "oracles exported")
