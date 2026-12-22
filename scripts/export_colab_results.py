#!/usr/bin/env python3
"""Pack notebook outputs into <name>_<UTC>.zip with repository-relative paths, MANIFEST.json (sha256 of every file)
and SHA256SUMS.txt. Mock outputs (MOCK_NOT_A_RESULT) are never packed.
  python scripts/export_colab_results.py --name colab_11_competitors --paths results/advanced_comparisons ...
Without --paths, every results/ area is packed."""
import argparse, datetime, hashlib, json, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
AREAS = ["results/semantic_encoder", "results/genuine_llm_generation", "results/llm_judges", "results/advanced_comparisons",
         "results/external_validation", "results/statistical_analysis", "results/publication_figures"]
ap = argparse.ArgumentParser()
ap.add_argument("--name", default="colab_results")
ap.add_argument("--paths", nargs="*", default=AREAS)
ap.add_argument("--areas", nargs="*", default=None, help="legacy: names under results/")
a = ap.parse_args()
paths = [f"results/{x}" for x in a.areas] if a.areas else a.paths
stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
out = ROOT / f"{a.name}_{stamp}.zip"
man = {"created": stamp, "paths": paths, "files": {}}
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for rel in paths:
        p = ROOT / rel
        files = [p] if p.is_file() else sorted(x for x in p.rglob("*") if x.is_file()) if p.exists() else []
        for f in files:
            if "MOCK_NOT_A_RESULT" in f.parts or "_by_project" in f.parts:
                continue
            r = str(f.relative_to(ROOT)); z.write(f, r)
            man["files"][r] = hashlib.sha256(f.read_bytes()).hexdigest()
    z.writestr("MANIFEST.json", json.dumps(man, indent=1))
    z.writestr("SHA256SUMS.txt", "".join(f"{h}  {r}\n" for r, h in sorted(man["files"].items())))
print(out, len(man["files"]), "files")
