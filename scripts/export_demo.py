#!/usr/bin/env python3
"""Export an offline snapshot of STORED experiment outputs for the no-backend demo mode.

Nothing is synthesised: every number comes from results/ and every verification output
was produced by the B7 fold model that did NOT see the instance (repetition 0).
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "decision-engine"), str(ROOT / "java-analyzer")]
from goengine import metrics as MT  # noqa: E402
from goengine.features import Evidence, doc_examples, graph_features, requirement_alignment  # noqa: E402

RES = ROOT / "results"
OUT = ROOT / "frontend/public/demo"
(OUT / "bugs").mkdir(parents=True, exist_ok=True)


def clean(x):
    if isinstance(x, float) and (np.isnan(x) or np.isinf(x)):
        return None
    if isinstance(x, (np.floating,)):
        return clean(float(x))
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return [clean(v) for v in x]
    return x


summ = pd.read_csv(RES / "tables/summary_mean.csv")
ci = pd.read_csv(RES / "tables/bootstrap_ci_repeat0.csv").set_index("method")
paired = pd.read_csv(RES / "tables/paired_tests_repeat0.csv")
oof = pd.read_csv(RES / "raw/oof_predictions.csv.gz")
o0 = oof[oof.repeat == 0]
manifest = json.loads((RES / "processed/run_manifest.json").read_text())
dataset = json.loads((RES / "processed/dataset_summary.json").read_text())

rc, rel = {}, {}
for m, g in o0.groupby("method"):
    if g.p_valid.isna().all():
        continue
    cov, risk = MT.risk_coverage(g.y.values, g.p_valid.values)
    step = max(1, len(cov) // 120)
    rc[m] = {"coverage": cov[::step].round(4).tolist(), "risk": risk[::step].round(4).tolist()}
    bins = np.linspace(0, 1, 11)
    idx = np.clip(np.digitize(g.p_valid, bins) - 1, 0, 9)
    rel[m] = {"bin_mid": ((bins[:-1] + bins[1:]) / 2).round(2).tolist(),
              "observed": [float(g.y[idx == b].mean()) if (idx == b).any() else 0.0 for b in range(10)],
              "count": [int((idx == b).sum()) for b in range(10)]}

ver = {}
for ln in (RES / "raw/heldout_verifications_B7_r0.jsonl").read_text().splitlines():
    d = json.loads(ln)
    d["source"] = "stored held-out output (repetition 0)"
    ver[d["instance_id"]] = d

# defense examples chosen by rule (first match in instance order), not by hand
by_bug = {}
for f in sorted((ROOT / "datasets/processed").glob("*/*.json")):
    if f.parent.name == "external_molinelli":  # third-party data without a license: not redistributed
        continue
    js = json.loads(f.read_text())
    if js.get("status") == "ok" and js.get("instances"):
        by_bug[f.stem] = js["instances"]
examples = {}
for b, insts in by_bug.items():
    for i in insts:
        v = ver.get(i["instance_id"])
        if v is None:
            continue
        if "green_wrong" not in examples and i["exec_buggy"] == "P" and i["label"] == "INVALID" and v["verdict"]["choice"] != "VALID":
            examples["green_wrong"] = i["instance_id"]
        if "red_right" not in examples and i["exec_buggy"] in ("F", "E") and i["label"] == "VALID" and v["action"]["choice"] == "BUG_FINDING":
            examples["red_right"] = i["instance_id"]
        if "uncertain" not in examples and v["verdict"]["choice"] == "UNKNOWN":
            examples["uncertain"] = i["instance_id"]

ext = None
if (RES / "tables/external_validation.csv").exists():
    e = pd.read_csv(RES / "tables/external_validation.csv")
    ext = {"methods": clean(e.to_dict("records")), "note": "Trained on all Commons Lang oracles, tested on Commons Math (project held out)."}

summary = {
    "provenance": {"source": "results/ (experiments/run_experiments.py)", "generated_at": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()),
                   "git_commit": manifest.get("git_commit"), "protocol": manifest.get("protocol")},
    "dataset": dataset, "methods": clean(summ.to_dict("records")),
    "ci": clean(ci.to_dict("index")), "risk_coverage": rc, "reliability": rel,
    "paired": clean(paired.to_dict("records")), "external": ext, "defense_examples": examples,
}
(OUT / "summary.json").write_text(json.dumps(summary))
bugs = pd.read_csv(RES / "processed/bug_inclusion_log.csv")
(OUT / "bugs.json").write_text(json.dumps(clean(bugs.drop(columns=["excluded_oracles"], errors="ignore").to_dict("records"))))
for b, insts in by_bug.items():
    out = []
    for i in insts:
        ev = Evidence(i)
        j = dict(i)
        j["evidence_summary"] = {"doc_examples": doc_examples(i.get("requirement", "")),
                                 "doc_status": requirement_alignment(ev)["doc_status"], "graph": graph_features(ev)}
        j["verification"] = ver.get(i["instance_id"])
        out.append(j)
    (OUT / "bugs" / f"{b}.json").write_text(json.dumps({"bug": b, "instances": clean(out)}))
print("demo snapshot:", len(by_bug), "bugs;", "examples:", examples)
