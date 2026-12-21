#!/usr/bin/env python3
"""Pack notebook outputs into colab_results_<UTC>.zip (repository-relative paths + MANIFEST.json with sha256)."""
import argparse, datetime, hashlib, json, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
AREAS = ["semantic_encoder", "genuine_llm_generation", "llm_judges", "advanced_comparisons", "external_validation",
         "statistical_analysis", "publication_figures"]
ap = argparse.ArgumentParser(); ap.add_argument("--areas", nargs="*", default=AREAS); a = ap.parse_args()
stamp = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
out = ROOT / f"colab_results_{stamp}.zip"; man = {"created": stamp, "files": {}}
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for ar in a.areas:
        for f in sorted((ROOT / "results" / ar).rglob("*")) if (ROOT / "results" / ar).exists() else []:
            if f.is_file() and "MOCK_NOT_A_RESULT" not in f.parts:
                rel = str(f.relative_to(ROOT)); z.write(f, rel)
                man["files"][rel] = hashlib.sha256(f.read_bytes()).hexdigest()
    z.writestr("MANIFEST.json", json.dumps(man, indent=1))
print(out, len(man["files"]), "files")
