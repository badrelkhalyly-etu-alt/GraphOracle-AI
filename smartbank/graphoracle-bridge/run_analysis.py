#!/usr/bin/env python3
"""One GraphOracle-AI analysis run in its own directory - shared by the Docker mode and the Maven plugin.

    python graphoracle-bridge/run_analysis.py --mode docker|maven|local [--variants defective,correct]
                                              [--out reports/<mode>/<run-id>] [--run-id ID]

Stages (each timed, logged to <run>/execution.log and recorded in <run>/run_manifest.json):
  1. frozen-model integrity check (SHA-256 of candidate_S3_text_soeg_exec.pkl against FROZEN_S3.json)
  2. go_bridge.py per variant: assertion extraction, compilation, test execution (2 runs, JaCoCo), focal method,
     Javadoc and CFG extraction, frozen SEV scoring and frozen decision policy (unchanged research code)
  3. make_viewer.py per variant (interactive viewer + traceability matrix) inside the run directory
  4. export_run.py: assertions.csv, predictions.csv, decisions.json, execution_metrics.json, cfg/, soeg/,
     verification_report.html, SHA256SUMS.txt
Never writes outside the run directory except the scratch work directory; never overwrites another run.
Exit code: 0 success, 2 integrity failure, 3 stage failure.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
SB = HERE.parent


def find_repo() -> Path:
    for c in (os.environ.get("GRAPHORACLE_HOME"), SB.parent, SB.parent / "GraphOracle-AI", SB / "GraphOracle-AI"):
        if c and (Path(c) / "campaign/models/FROZEN_S3.json").exists():
            return Path(c).resolve()
    sys.exit("GraphOracle-AI repository not found: set GRAPHORACLE_HOME")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default=os.environ.get("GO_RUN_MODE", "local"))
    ap.add_argument("--variants", default="defective,correct")
    ap.add_argument("--run-id", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--work", default=None, help="scratch dir (default: /tmp/graphoracle-work-<id> if writable)")
    a = ap.parse_args()
    variants = [v.strip() for v in a.variants.split(",") if v.strip()]
    for v in variants:
        if v not in ("defective", "correct"):
            sys.exit(f"unsupported variant {v!r}")
    rid = a.run_id or datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + f"-{a.mode}"
    run = Path(a.out) if a.out else SB / "reports" / a.mode / rid
    if run.exists() and any(run.iterdir()):
        sys.exit(f"run directory {run} already exists and is not empty - refusing to overwrite")
    run.mkdir(parents=True, exist_ok=True)
    work = Path(a.work) if a.work else Path(os.environ.get("TMPDIR", "/tmp" if os.name != "nt" else os.environ["TEMP"])) / f"graphoracle-work-{rid}"
    log = open(run / "execution.log", "w", encoding="utf-8")
    repo = find_repo()

    def say(msg):
        line = f"[{datetime.now(timezone.utc).isoformat(timespec='seconds')}] {msg}"
        print(line, flush=True); log.write(line + "\n"); log.flush()

    manifest = {"run_id": rid, "mode": a.mode, "variants": variants, "run_dir": str(run),
                "label": "Independent educational demonstration - not part of the original scientific benchmark.",
                "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "host": {"platform": platform.platform(), "python": platform.python_version(),
                         "container": os.path.exists("/.dockerenv")},
                "graphoracle_home": str(repo), "stages": []}
    try:
        manifest["graphoracle_commit"] = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True,
                                                        text=True).stdout.strip() or None
    except OSError:
        manifest["graphoracle_commit"] = None
    try:
        import numpy, pandas, scipy, sklearn  # noqa: F401
        manifest["python_packages"] = {m.__name__: m.__version__ for m in (numpy, pandas, scipy, sklearn)}
    except Exception as e:  # pragma: no cover
        manifest["python_packages"] = {"error": str(e)}

    def stage(name, cmd=None, fn=None):
        say(f"STAGE {name} - start")
        t = time.time(); rc = 0; err = ""
        try:
            if cmd:
                p = subprocess.Popen(cmd, cwd=SB, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                for line in p.stdout:
                    say("  " + line.rstrip())
                rc = p.wait()
            else:
                fn()
        except Exception as e:
            rc, err = 1, repr(e)
        d = round(time.time() - t, 2)
        manifest["stages"].append({"stage": name, "seconds": d, "exit_code": rc, "error": err,
                                   "command": " ".join(cmd) if cmd else None})
        say(f"STAGE {name} - {'OK' if rc == 0 else 'FAILED rc=' + str(rc)} ({d} s) {err}")
        return rc

    def integrity():
        meta = json.loads((repo / "campaign/models/FROZEN_S3.json").read_text())["candidate_S3"]
        h = hashlib.sha256((repo / "campaign/models" / meta["file"]).read_bytes()).hexdigest()
        manifest["model"] = {"file": meta["file"], "sha256": h, "expected_sha256": meta["sha256"],
                             "weights": meta["weights"], "tau_V": meta["tau_V"], "tau_I": meta["tau_I"]}
        say(f"  model {meta['file']} sha256={h}")
        if h != meta["sha256"]:
            raise RuntimeError("frozen model checksum mismatch")

    code = 0
    if stage("01_model_integrity", fn=integrity) != 0:
        code = 2
    else:
        py = sys.executable
        for v in variants:
            if stage(f"02_bridge_{v}", [py, "graphoracle-bridge/go_bridge.py", "--under-test", v, "--out", str(run),
                                       "--work", str(work / v)]) != 0:
                code = 3; break
            if stage(f"03_viewer_{v}", [py, "graphoracle-bridge/make_viewer.py", v, str(run)]) != 0:
                code = 3; break
        if code == 0 and stage("04_export", [py, "graphoracle-bridge/export_run.py", str(run)]) != 0:
            code = 3
    manifest["finished_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    manifest["exit_code"] = code
    for v in variants:
        f = run / f"verification_{v}.json"
        if f.exists():
            d = json.loads(f.read_text(encoding="utf-8"))
            from collections import Counter
            manifest.setdefault("summary", {})[v] = {"assertions": len(d["results"]), "excluded": len(d["meta"]["excluded"]),
                                                    "actions": dict(Counter(r["action"] for r in d["results"]))}
    (run / "run_manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    say(f"RUN {rid} finished with exit code {code}; reports in {run}")
    log.close()
    # SHA256SUMS last, so that it covers execution.log and run_manifest.json
    sys.path.insert(0, str(HERE))
    from export_run import sha256sums
    sha256sums(run)
    sys.exit(code)


if __name__ == "__main__":
    main()
