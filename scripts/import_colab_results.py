#!/usr/bin/env python3
"""Import a Colab results archive: every sha256 is checked and only these prefixes are accepted:
results/, campaign/results/, experiments/llm_corpus/generated_<family>/, paper/figures/."""
import hashlib, json, sys, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OK = ("results/", "campaign/results/", "experiments/llm_corpus/generated_", "paper/figures/")
z = zipfile.ZipFile(sys.argv[1]); man = json.loads(z.read("MANIFEST.json"))
for rel, h in man["files"].items():
    p = Path(rel)
    if p.is_absolute() or ".." in p.parts or not rel.startswith(OK):
        sys.exit(f"refused path {rel}")
    data = z.read(rel)
    if hashlib.sha256(data).hexdigest() != h:
        sys.exit(f"checksum mismatch {rel}")
for rel in man["files"]:
    (ROOT / rel).parent.mkdir(parents=True, exist_ok=True); (ROOT / rel).write_bytes(z.read(rel))
print("imported", len(man["files"]), "files; next: make reproduce-final")
