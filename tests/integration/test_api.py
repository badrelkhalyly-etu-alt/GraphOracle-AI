"""Integration: FastAPI engine end to end on a stored real-bug instance."""
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.skipif(not (ROOT / "models/tier1_b7_full.pkl").exists(), reason="run `make train` first")


def client():
    from goengine.api import app
    return TestClient(app)


def test_health_and_cfg():
    c = client()
    assert c.get("/health").json()["status"] == "ok"
    src = (ROOT / "java-analyzer/tests/fixtures/Fixtures.java").read_text()
    r = c.post("/cfg", json={"source": src, "method": "ifElse"}).json()
    assert r["cfg"]["metrics"]["cyclomatic_decisions"] == 2 and r["graphml"].startswith("<?xml")


def test_verify_strips_ground_truth_and_returns_typed_decisions():
    inst = json.loads((ROOT / "datasets/processed/lang/Lang-1.json").read_text())["instances"][0]
    out = client().post("/verify", json=inst).json()
    assert set(out["stripped_ground_truth_fields"]) >= {"label", "label_cell", "variant"}
    assert out["verdict"]["choice"] in ("VALID", "INVALID", "UNKNOWN")
    assert out["action"]["choice"] in ("ACCEPT", "REJECT", "BUG_FINDING", "HUMAN_REVIEW")
    kinds = {s["name"]: s["kind"] for s in out["scores"]}
    assert kinds["requirement_alignment"] == "heuristic_score"
    assert kinds["oracle_validity"] == "calibrated_probability"
