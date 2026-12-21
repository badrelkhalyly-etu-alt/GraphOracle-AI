#!/usr/bin/env python3
"""Execute every notebook from a clean kernel (nbclient) and store the executed copy in place."""
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
failed = []
COLAB_ONLY = {"09_semantic_encoder_colab.ipynb", "10_open_weight_llm_generation_colab.ipynb", "11_advanced_llm_judges.ipynb"}
only = set(sys.argv[1:])
for p in sorted((ROOT / "notebooks").glob("*.ipynb")):
    if p.name in COLAB_ONLY or (only and p.name not in only):
        print("SKIP", p.name, "(needs the Hugging Face Hub / GPU)" if p.name in COLAB_ONLY else "")
        continue
    nb = nbformat.read(p, as_version=4)
    try:
        NotebookClient(nb, timeout=1800, kernel_name="python3", resources={"metadata": {"path": str(p.parent)}}).execute()
        nbformat.write(nb, p)
        print("OK  ", p.name)
    except Exception as e:  # report the exact blocker, never fake outputs
        failed.append(p.name)
        print("FAIL", p.name, repr(e)[:400])
sys.exit(1 if failed else 0)
