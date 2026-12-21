#!/usr/bin/env python3
"""Import a colab_results_*.zip into the repository after checking every sha256 and refusing paths outside results/."""
import hashlib, json, sys, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
z = zipfile.ZipFile(sys.argv[1]); man = json.loads(z.read("MANIFEST.json"))
for rel, h in man["files"].items():
    p = Path(rel)
    if p.is_absolute() or ".." in p.parts or p.parts[0] != "results":
        sys.exit(f"refused path {rel}")
    data = z.read(rel)
    if hashlib.sha256(data).hexdigest() != h:
        sys.exit(f"checksum mismatch {rel}")
    (ROOT / p).parent.mkdir(parents=True, exist_ok=True); (ROOT / p).write_bytes(data)
print("imported", len(man["files"]), "files; now run: make reproduce-final")
