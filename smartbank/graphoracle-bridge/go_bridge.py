#!/usr/bin/env python3
"""SmartBank -> GraphOracle-AI integration bridge.

Applies the ACTUAL frozen GraphOracle-AI verifier (semantic-evidence verifier, SEV,
campaign/models/candidate_S3_text_soeg_exec.pkl, SHA-256 checked against FROZEN_S3.json) to the SmartBank
demonstration oracles. Nothing is re-trained, re-thresholded or simulated.

Pipeline (the research functions are imported unchanged from the GraphOracle-AI repository):
  1. compile the oracle suite against the version under test (default: the defective SmartBank variant) and
     against the reference version (the correct variant), with the GraphOracle runtime;
  2. extract every assertion (goanalyzer.instrument.extract_assertions) and instrument it as a soft assertion;
  3. run each test twice on each version; record per-assertion outcomes and, on the version under test,
     JaCoCo line coverage per test method;
  4. resolve the focal method, extract its Javadoc (requirement), source and CFG (goanalyzer);
  5. build instances in the research schema; ground-truth fields (reference outcome, label) are computed from
     the reference version ONLY for evaluation and are removed before inference;
  6. score with the frozen SEV model and apply the frozen operational policy (class-specific thresholds tau_V,
     tau_I; decision table of the manuscript, Table 4).

Usage:
  python go_bridge.py [--under-test defective|correct] [--out ../reports]

Environment:
  GRAPHORACLE_HOME  path of a GraphOracle-AI checkout (default: the enclosing repository when SmartBank is its
                    smartbank/ folder, then ../GraphOracle-AI next to SmartBank)
  GO_JDK_HOME       JDK 17+ home (default: JAVA_HOME)
  GO_JARS / GO_JACOCO  default to ../lib/junit and ../lib/jacoco of SmartBank
The language-specific steps are grouped in JavaJUnit4Adapter so that other language adapters can be added later;
only Java/JUnit 4 is implemented.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import pickle
import shutil
import sys
import time
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
SB = HERE.parent


def _find_repo() -> Path:
    for c in (os.environ.get("GRAPHORACLE_HOME"), SB.parent, SB.parent / "GraphOracle-AI", SB / "GraphOracle-AI",
              SB.parent / "graphoracle-ai"):
        if c and (Path(c) / "campaign/models/FROZEN_S3.json").exists():
            return Path(c).resolve()
    sys.exit("GraphOracle-AI repository not found: set GRAPHORACLE_HOME (see docs/INSTALL_*.md).")


REPO = _find_repo()
os.environ.setdefault("GO_JDK_HOME", os.environ.get("JAVA_HOME", ""))
os.environ.setdefault("GO_JARS", str(SB / "lib/junit"))
os.environ.setdefault("GO_JACOCO", str(SB / "lib/jacoco"))
sys.path[:0] = [str(REPO / p) for p in ("java-analyzer", "decision-engine", "experiments", "campaign/experiments")]

from goanalyzer.cfg import build_cfg  # noqa: E402
from goanalyzer.instrument import extract_assertions, instrument  # noqa: E402
from goanalyzer.resolve import TypeAwareResolver  # noqa: E402
from goanalyzer.semantic_graph import soeg_features, SOEG_KEYS  # noqa: E402
from goanalyzer import execution as ex  # noqa: E402
from build_dataset import SourceIndex, agg_outcome  # noqa: E402
from fusionlib import decide  # noqa: E402

GROUND_TRUTH_FIELDS = ("label_exec_fixed", "label", "label_cell")


# ------------------------------------------------------------------------------------------------ frozen model
@dataclass
class FrozenSEV:
    model: object
    sha256: str
    tau_V: float
    tau_I: float
    weights: list

    @classmethod
    def load(cls) -> "FrozenSEV":
        meta = json.loads((REPO / "campaign/models/FROZEN_S3.json").read_text())["candidate_S3"]
        f = REPO / "campaign/models" / meta["file"]
        h = hashlib.sha256(f.read_bytes()).hexdigest()
        if h != meta["sha256"]:
            sys.exit(f"Frozen SEV checksum mismatch: {h} != {meta['sha256']} - refusing to run.")
        return cls(pickle.loads(f.read_bytes()), h, float(meta["tau_V"]), float(meta["tau_I"]), meta["weights"])

    def score(self, insts: list[dict]) -> tuple[list[float], list[list[float]]]:
        clean = [{k: v for k, v in i.items() if k not in GROUND_TRUTH_FIELDS} for i in insts]
        z = self.model.decision_values(clean)
        p = self.model.predict_proba(clean)
        return [float(x) for x in p], [[float(v) for v in row] for row in z]


def operational_action(verdict: float, outcome: str) -> str:
    """Decision table of the manuscript (R2-R5); structurally invalid tests do not occur here (all compile)."""
    if verdict != verdict:  # NaN -> abstention
        return "HUMAN_REVIEW"
    if verdict == 0.0:
        return "REJECT"
    return "ACCEPT" if outcome == "P" else "BUG_FINDING"


# ------------------------------------------------------------------------------------------------ Java adapter
class JavaJUnit4Adapter:
    """Language adapter: Java sources + JUnit 4 oracles, executed with the GraphOracle runtime and JaCoCo."""

    language = "java"

    def __init__(self, src_under_test: Path, src_reference: Path, test_root: Path, work: Path):
        self.ut, self.ref, self.tests, self.work = src_under_test, src_reference, test_root, work
        work.mkdir(parents=True, exist_ok=True)
        self.runtime = ex.runtime_classes(work)

    def test_classes(self) -> dict[str, str]:
        out = {}
        for p in sorted(self.tests.rglob("*Test.java")):
            fqn = ".".join(p.relative_to(self.tests).with_suffix("").parts)
            out[fqn] = p.read_text()
        return out

    def run(self, classes: dict[str, tuple[str, list]], version: Path, tag: str, coverage: bool):
        ov = self.work / f"overlay_{tag}"
        shutil.rmtree(ov, ignore_errors=True)
        files = []
        for c, (src, dev) in classes.items():
            p = ov / (c.replace(".", "/") + ".java")
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(instrument(src, dev, []))
            files.append(p)
        out = self.work / f"cls_{tag}"
        cr = ex.compile_tests(files, [ov, version], out, self.runtime, release="17")
        if cr.returncode != 0:
            raise RuntimeError(f"compilation failed ({tag}):\n{cr.stderr[-3000:]}")
        tests = [f"{c}::{a.test_method}" for c, (_, dev) in classes.items() for a in dev]
        tests = sorted(set(tests))
        runs, cov = [], {}
        for k in range(2):
            agg = {}
            recs, _ = ex.run_tests(out, self.runtime, tests, self.work / f"{tag}_{k}.jsonl")
            for r in recs:
                cls = r["test"].split("::")[0]
                for aid, lst in r["asserts"].items():
                    agg[f"{cls}::{aid}"] = (agg_outcome([tuple(x) for x in lst]),
                                            next((x[1] for x in lst if x[0] == "F"), ""))
            runs.append(agg)
        if coverage:
            for t in tests:
                ef = self.work / f"jacoco_{tag}_{t.split('::')[1]}.exec"
                ex.run_tests(out, self.runtime, [t], self.work / f"{tag}_cov.jsonl", jacoco_exec=ef)
                if ef.exists():
                    cov[t] = ex.jacoco_lines(ef, out, version, self.work)
        return runs, cov


def build_instances(adapter: JavaJUnit4Adapter, label_under_test: str, stages: dict | None = None):
    stages = {} if stages is None else stages
    ts = time.time()
    classes = {c: (src, extract_assertions(src, c, None)) for c, src in adapter.test_classes().items()}
    stages["assertion_extraction"] = round(time.time() - ts, 3)
    t0 = time.time()
    ut_runs, cov = adapter.run(classes, adapter.ut, "under_test", coverage=True)
    stages["test_execution_under_test_with_jacoco"] = round(time.time() - t0, 3)
    tr = time.time()
    ref_runs, _ = adapter.run(classes, adapter.ref, "reference", coverage=False)
    stages["test_execution_reference_labels_only"] = round(time.time() - tr, 3)
    exec_seconds = time.time() - t0
    ta = time.time()
    index = SourceIndex(adapter.ut)
    instances, excluded = [], []
    for c, (src, dev) in classes.items():
        focal_guess = c.split(".")[-1].removesuffix("Test")
        for a in dev:
            key = f"{c}::{a.id}"
            b = [r.get(key, ("N", ""))[0] for r in ut_runs]
            f = [r.get(key, ("N", ""))[0] for r in ref_runs]
            if "N" in b + f or len(set(b)) > 1 or len(set(f)) > 1 or "E" in f:
                excluded.append({"assertion": key, "reason": "not reached, flaky or erroring on reference"})
                continue
            path, m, how = index.resolve(a.qualified_calls, focal_guess)
            if m is None:
                path, m, how = TypeAwareResolver(index).resolve(a.actual, src, a.test_method, a.stmt_start)
            if m is None:
                excluded.append({"assertion": key, "reason": "focal method not resolved"})
                continue
            cfg = build_cfg(m.node, m.signature)
            rel = str(path.relative_to(adapter.ut))
            lines = cov.get(f"{c}::{a.test_method}", {}).get(rel, {})
            msrc, _ = index.methods(path)
            instances.append({
                "instance_id": f"SmartBank:{c.split('.')[-1]}:{a.id}", "project": "SmartBank",
                "bug": f"SmartBank-{label_under_test}", "bug_num": 0, "test_class": c, "test_method": a.test_method,
                "assert_id": a.id, "variant": "dev", "parent": a.id, "assert_kind": a.kind, "assert_text": a.text,
                "expected": a.expected, "actual": a.actual, "message": a.message, "traced_from": a.traced_from,
                "focal": {"file": rel, "class": m.class_name, "method": m.name, "signature": m.signature,
                          "start_line": m.start_line, "end_line": m.end_line, "resolution": how},
                "requirement": m.javadoc,
                "method_source": "\n".join(msrc.splitlines()[m.start_line - 1:m.end_line]),
                "cfg": cfg.to_dict(),
                "coverage": {str(k): v for k, v in lines.items() if m.start_line <= k <= m.end_line},
                "exec_buggy": b[0],
                # ---------------- ground truth (evaluation only; removed before inference) ----------------
                "label_exec_fixed": f[0],
                "label": "VALID" if f[0] == "P" else "INVALID",
                "label_cell": ("F" if b[0] == "E" else b[0]) + f[0],
            })
    stages["focal_resolution_javadoc_cfg_instances"] = round(time.time() - ta, 3)
    return instances, excluded, exec_seconds


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--under-test", choices=["defective", "correct"], default="defective")
    ap.add_argument("--out", default=str(SB / "reports"))
    ap.add_argument("--work", default=str(SB / "build/graphoracle-work"),
                    help="scratch directory for compiled overlays and JaCoCo files (default: build/graphoracle-work)")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    core = SB / "smartbank-core/src"
    ut = core / ("defective/java" if a.under_test == "defective" else "main/java")
    adapter = JavaJUnit4Adapter(ut, core / "main/java", SB / "graphoracle-oracles/src/test/java", Path(a.work))
    stages = {}
    tl = time.time()
    sev = FrozenSEV.load()
    stages["model_load_and_sha256_check"] = round(time.time() - tl, 3)
    insts, excluded, exec_s = build_instances(adapter, a.under_test, stages)
    t0 = time.time()
    p, z = sev.score(insts)
    infer_ms = 1000 * (time.time() - t0) / max(1, len(insts))
    stages["sev_scoring"] = round(time.time() - t0, 3)
    import numpy as np
    verdicts = decide("classwise", np.array(p), (sev.tau_V, sev.tau_I))
    scen = {}
    sf = SB / "graphoracle-oracles/scenarios.csv"
    if sf.exists():
        with open(sf) as fh:
            scen = {r["test_method"]: r for r in csv.DictReader(fh)}
    results = []
    for inst, pi, zi, v in zip(insts, p, z, verdicts):
        action = operational_action(v, inst["exec_buggy"])
        s = scen.get(inst["test_method"], {})
        results.append({
            "requirement_id": s.get("requirement", ""), "category": s.get("category", ""),
            "scenario": s.get("scenario", ""),
            "java_class": inst["focal"]["class"], "focal_method": inst["focal"]["signature"],
            "focal_file": inst["focal"]["file"], "focal_lines": [inst["focal"]["start_line"], inst["focal"]["end_line"]],
            "test_class": inst["test_class"], "test_method": inst["test_method"], "assertion_id": inst["assert_id"],
            "assertion_source": inst["assert_text"], "expected": inst["expected"], "actual_expression": inst["actual"],
            "junit_status_under_test": {"P": "PASS", "F": "FAIL", "E": "ERROR"}[inst["exec_buggy"]],
            "probability_valid": round(pi, 4),
            "thresholds": {"tau_V": sev.tau_V, "tau_I": sev.tau_I},
            "verdict": "VALID" if v == 1.0 else ("INVALID" if v == 0.0 else "UNKNOWN"),
            "action": action,
            "channel_decision_values": dict(zip(["text", "soeg", "execution"], [round(x, 4) for x in zi])),
            "soeg_features": {k: soeg_features({kk: vv for kk, vv in inst.items() if kk not in GROUND_TRUTH_FIELDS})[k]
                              for k in SOEG_KEYS},
            "requirement_text": inst["requirement"], "method_source": inst["method_source"],
            "cfg": inst["cfg"], "coverage": inst["coverage"],
            "ground_truth": {"reference_outcome": inst["label_exec_fixed"], "label": inst["label"],
                             "cell": inst["label_cell"]},
            "processing_ms": round(infer_ms, 2),
        })
    meta = {"model": "GraphOracle-AI semantic-evidence verifier (SEV), frozen", "model_file":
            "campaign/models/candidate_S3_text_soeg_exec.pkl", "sha256": sev.sha256,
            "fusion_weights": dict(zip(["text", "soeg", "execution"], sev.weights)),
            "tau_V": sev.tau_V, "tau_I": sev.tau_I,
            "version_under_test": a.under_test, "reference_version": "correct",
            "graphoracle_repo": str(REPO), "n_assertions": len(results), "excluded": excluded,
            "execution_seconds": round(exec_s, 1), "inference_ms_per_assertion": round(infer_ms, 2),
            "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"), "stage_seconds": stages}
    (out / f"verification_{a.under_test}.json").write_text(json.dumps({"meta": meta, "results": results}, indent=1))
    cols = ["requirement_id", "category", "test_class", "test_method", "assertion_source", "focal_method",
            "junit_status_under_test", "probability_valid", "verdict", "action"]
    with open(out / f"verification_{a.under_test}.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(cols + ["reference_label", "label_cell"])
        for r in results:
            w.writerow([r[c] for c in cols] + [r["ground_truth"]["label"], r["ground_truth"]["cell"]])
    from collections import Counter
    print(json.dumps({"assertions": len(results), "excluded": len(excluded),
                      "actions": Counter(r["action"] for r in results),
                      "sha256": sev.sha256[:16], "tau": (sev.tau_V, sev.tau_I)}, indent=1))


if __name__ == "__main__":
    main()
