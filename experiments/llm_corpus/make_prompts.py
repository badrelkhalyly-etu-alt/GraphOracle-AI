#!/usr/bin/env python3
"""Build zero-shot test-generation prompts for the patched (focal) method of each GO-D4J/Lang bug.

Prompt content (what a test generator sees in practice): package and class name, the focal method's Javadoc and
BUGGY source, nothing from the fixed version, the developer tests, the bug report or our labels. The patched
method is located from the Defects4J source patch (only its line position is used)."""
import json, re, subprocess, sys, tempfile, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "java-analyzer"), str(ROOT / "experiments")]
from goanalyzer.parse import parse, iter_methods
from build_dataset import D4J, REPOS, layout, materialise, sh

PROMPT = """You are a Java developer. Write a JUnit 4 test class `{cls}LLMTest` in package `{pkg}` that tests the method below.
Use only the public API of `{cls}` and the JDK. Each test method must contain concrete assertions (assertEquals/assertTrue/assertFalse/assertNull/assertNotNull) with expected values that follow the documented behaviour. Return only Java code.

// {pkg}.{cls}
{source}
"""

def patched_method(buggy: Path, src_dir: str, patch: Path):
    txt = patch.read_text(errors="replace")
    f = re.search(r"^\+\+\+ b/(\S+)", txt, re.M).group(1)
    hunk = int(re.search(r"^@@ -\d+(?:,\d+)? \+(\d+)", txt, re.M).group(1))
    src = (buggy / f).read_text(errors="replace")
    ms = [m for m in iter_methods(parse(src)) if m.start_line <= hunk + 3 <= m.end_line]
    if not ms:
        return None
    m = ms[-1]
    lines = src.splitlines()
    jd_start = m.start_line - 1
    while jd_start > 0 and lines[jd_start - 1].strip().startswith(("*", "/**", "@")):
        jd_start -= 1
    pkg = re.search(r"^package\s+([\w.]+);", src, re.M).group(1)
    return {"file": f, "package": pkg, "class": m.class_name.split(".")[0], "method": m.name,
            "signature": m.signature, "source": "\n".join(lines[jd_start:m.end_line])}

bugs = json.loads(sys.argv[1]) if len(sys.argv) > 1 else None
PROJECT = sys.argv[2] if len(sys.argv) > 2 else "Lang"
OUTFILE = ROOT / "experiments/llm_corpus" / (sys.argv[3] if len(sys.argv) > 3 else "prompts.json")
rows = {r.split(",")[0]: r.split(",") for r in (D4J / PROJECT / "active-bugs.csv").read_text().splitlines()[1:]}
out = []
for bid in bugs:
    _, rb, rf = rows[str(bid)][:3]
    tmp = Path(tempfile.mkdtemp())
    materialise(REPOS[PROJECT], rf, tmp / "b")
    sh(f"patch -p1 -s --no-backup-if-mismatch -d {tmp/'b'} < {D4J/PROJECT/'patches'/f'{bid}.src.patch'}")
    pm = patched_method(tmp / "b", layout(PROJECT, rf, rb)[0], D4J / PROJECT / "patches" / f"{bid}.src.patch")
    shutil.rmtree(tmp)
    if pm:
        pm["bug"] = f"{PROJECT}-{bid}"
        pm["prompt"] = PROMPT.format(cls=pm["class"], pkg=pm["package"], source=pm["source"])
        out.append(pm)
        print(pm["bug"], pm["signature"][:90], len(pm["source"].splitlines()), "lines")
OUTFILE.write_text(json.dumps(out, indent=1))
