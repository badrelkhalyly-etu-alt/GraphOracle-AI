"""Regression: released dataset is intact, schema-conformant and leakage-safe."""
import hashlib
import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[2]
REL = ROOT / "datasets/release"
SCHEMA = ROOT / "decision-engine/goengine/schemas"


def test_checksums():
    for ln in (REL / "SHA256SUMS").read_text().splitlines():
        h, name = ln.split("  ")
        assert hashlib.sha256((REL / name).read_bytes()).hexdigest() == h, name


def test_instances_match_input_schema_once_labels_removed():
    schema = json.loads((SCHEMA / "verification_input.schema.json").read_text())
    cfg = json.loads((SCHEMA / "cfg.schema.json").read_text())
    resolver = jsonschema.RefResolver.from_schema(schema, store={"cfg.schema.json": cfg, cfg["$id"]: cfg})
    with (REL / "GO-D4J-lang.jsonl").open() as fh:
        for k, ln in enumerate(fh):
            if k >= 200:
                break
            inst = json.loads(ln)
            ev = {a: b for a, b in inst.items() if a not in ("label", "label_cell", "label_exec_fixed", "variant", "parent")}
            jsonschema.validate(ev, schema, resolver=resolver)


def test_labels_consistent_with_differential_cells():
    with (REL / "GO-D4J-lang.jsonl").open() as fh:
        for ln in fh:
            i = json.loads(ln)
            assert (i["label"] == "VALID") == (i["label_cell"][1] == "P")
