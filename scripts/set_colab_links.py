#!/usr/bin/env python3
"""Replace the OWNER/REPOSITORY/REVISION placeholders of README Colab badges after publication.
Usage: python scripts/set_colab_links.py OWNER REPOSITORY REVISION   (REVISION: release tag or commit sha)"""
import re, sys
from pathlib import Path
owner, repo, rev = sys.argv[1:4]
p = Path(__file__).resolve().parents[1] / "README.md"
t = p.read_text()
n = t.count("github/OWNER/REPOSITORY/blob/REVISION/")
t = t.replace("github/OWNER/REPOSITORY/blob/REVISION/", f"github/{owner}/{repo}/blob/{rev}/")
t = t.replace("<REPOSITORY_URL>", f"https://github.com/{owner}/{repo}.git")
p.write_text(t)
print(f"{n} Colab links set to {owner}/{repo}@{rev}; open each one to verify it loads the intended notebook.")
