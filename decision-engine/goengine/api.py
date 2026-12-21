"""FastAPI service of the AI & analysis layer.

Endpoints
  GET  /health
  POST /cfg               Java source + method name -> CFG (JSON, GraphML, metrics)
  POST /verify            evidence instance -> typed decisions (local provider)
  GET  /dataset/bugs      bug inclusion log of the stored dataset
  GET  /dataset/instances instances (optionally ?bug=Lang-1), ground truth included for evaluation views
  GET  /model             metadata of the loaded verifier (threshold, features, version)
No endpoint executes Java: execution is delegated to the isolated java-runner service.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "java-analyzer"))

from goanalyzer.cfg import cfg_from_source  # noqa: E402

from .decisions import LocalDecisionProvider, OptionalExternalDecisionProvider, ProviderNotConfigured  # noqa: E402
from .features import FORBIDDEN_KEYS  # noqa: E402
from .models import ProbModel  # noqa: E402

MODEL_PATH = Path(os.environ.get("GO_MODEL", ROOT / "models/tier1_b7_full.pkl"))
DATA_DIR = Path(os.environ.get("GO_DATA", ROOT / "datasets/processed"))

app = FastAPI(title="GraphOracle-AI decision engine", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

_provider: Optional[LocalDecisionProvider] = None


def provider() -> LocalDecisionProvider:
    global _provider
    if _provider is None:
        if not MODEL_PATH.exists():
            raise HTTPException(503, f"model not found at {MODEL_PATH}; run `make train`")
        _provider = LocalDecisionProvider(ProbModel.load(MODEL_PATH), model_version=MODEL_PATH.stem)
    return _provider


class CfgRequest(BaseModel):
    source: str
    method: str
    class_name: Optional[str] = None


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": MODEL_PATH.exists(), "external_provider": OptionalExternalDecisionProvider().configured()}


@app.post("/cfg")
def cfg(req: CfgRequest):
    try:
        g = cfg_from_source(req.source, req.method, req.class_name)
    except KeyError as e:
        raise HTTPException(404, str(e))
    return {"cfg": g.to_dict(), "graphml": g.to_graphml()}


@app.post("/verify")
def verify(instance: dict, provider_name: str = "local"):
    leaked = sorted(set(instance) & FORBIDDEN_KEYS - {"instance_id"})
    clean = {k: v for k, v in instance.items() if k not in FORBIDDEN_KEYS or k == "instance_id"}
    if provider_name == "external":
        try:
            return OptionalExternalDecisionProvider().verify(clean).to_dict()
        except ProviderNotConfigured as e:
            raise HTTPException(403, str(e))
    out = provider().verify(clean).to_dict()
    out["instance_id"] = instance.get("instance_id", "?")
    out["stripped_ground_truth_fields"] = leaked
    return out


@app.get("/model")
def model_info():
    m = provider().model
    return {"version": MODEL_PATH.stem, "view": m.view, "C": m.C, "platt": m.platt, "tau": m.tau,
            "scalar_features": m.names, "n_text_features": len(m.tfidf.vocabulary_) if m.tfidf else 0}


def _bug_files():
    return sorted(DATA_DIR.glob("*/*.json"))


@app.get("/dataset/bugs")
def bugs():
    out = []
    for f in _bug_files():
        js = json.loads(f.read_text())
        out.append({k: js.get(k) for k in ("project", "bug", "status", "reason", "n_instances", "report_id",
                                            "report_url", "revision_buggy", "revision_fixed")})
    return out


@app.get("/dataset/instances")
def instances(bug: Optional[str] = None, limit: int = 500):
    out = []
    for f in _bug_files():
        if bug and f.stem != bug:
            continue
        js = json.loads(f.read_text())
        out.extend(js.get("instances", []))
        if len(out) >= limit:
            break
    return out[:limit]
