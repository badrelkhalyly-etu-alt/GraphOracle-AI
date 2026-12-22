#!/usr/bin/env python3
"""Checks that the numbers of the (external) manuscript equal the stored experimental outputs.

1. The three result tables (tab_main_rows.tex, tab_matrix_rows.tex, tab_llm_rows.tex) are regenerated from the
   benchmark outputs into a temporary directory and must be byte-identical to the manuscript's copies.
2. Every number quoted in the text for the main claims is recomputed from campaign/results and must appear in the
   text in one of its printed forms (3-decimal value, or percentage/percentage points with one decimal).
The manuscript is not part of this repository: set GO_MANUSCRIPT_DIR (default ../graphoracle-paper).
Exits 1 if any check fails."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
MAN = Path(os.environ.get("GO_MANUSCRIPT_DIR", ROOT.parent / "graphoracle-paper"))
TEX = "\n".join(p.read_text() for p in sorted(MAN.glob("acc_*.tex")))
R = ROOT / "campaign/results"
fails, n = [], 0


def check(label, value, forms=("3", "pct")):
    global n
    n += 1
    cands = set()
    if "3" in forms:
        cands |= {f"{value:.3f}", f"{abs(value):.3f}"}
    if "2" in forms:
        cands |= {f"{value:.2f}", f"{abs(value):.2f}"}
    if "pct" in forms:
        cands |= {f"{100 * abs(value):.1f}"}
    if "int" in forms:
        cands |= {str(int(value))}
    ok = any(c in TEX for c in cands)
    print(("OK  " if ok else "MISS"), label, sorted(cands)[0])
    if not ok:
        fails.append(label)


# 1. tables
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([sys.executable, str(ROOT / "campaign/experiments/make_manuscript_tables.py")],
                   env={**os.environ, "GO_MANUSCRIPT_DIR": tmp}, check=True, capture_output=True)
    for f in ("tab_main_rows.tex", "tab_matrix_rows.tex", "tab_llm_rows.tex"):
        n += 1
        same = (Path(tmp) / f).read_text() == (MAN / f).read_text()
        print(("OK  " if same else "MISS"), "table", f, "identical to regenerated output")
        if not same:
            fails.append(f)

# 2. quoted numbers
M = {p: pd.read_csv(R / f"BENCH-{p}/metrics.csv").query("slice == 'all'").set_index("method") for p in ("e5", "e7")}
B = {p: pd.read_csv(R / f"BENCH-{p}/paired_bootstrap_holm.csv") for p in ("e5", "e7")}


def delta(p, b, e):
    r = B[p][(B[p].A == "SEV") & (B[p].B == b) & (B[p].endpoint == e)].iloc[0]
    return r


for p in ("e5", "e7"):
    for b, e in [("PF", "FAR"), ("PF", "FRR"), ("CV", "HRR"), ("B5_encoder_frozen_head", "HRR")]:
        check(f"{p} Δ SEV-{b} {e}", delta(p, b, e).delta)
    check(f"{p} Δ SEV-PF J", delta(p, "PF", "J(5,5)").delta, ("2",))
    check(f"{p} SEV HRR", M[p].at["SEV", "HRR"])
    check(f"{p} SEV auto bug detection", M[p].at["SEV", "auto_bug_det"])
check("e5 PF FAR", M["e5"].at["PF", "FAR"]); check("e5 PF FRR", M["e5"].at["PF", "FRR"])
check("e5 SEV FAR", M["e5"].at["SEV", "FAR"]); check("e5 PF MCC", M["e5"].at["PF", "MCC"])
check("e5 SEV MCC", M["e5"].at["SEV", "MCC"])
d = delta("e5", "B7_judge_deepseek", "FAR@0.40")
check("e5 Δ SEV-DeepSeek FAR@0.40", d.delta); check("  lo", d.lo); check("  hi", d.hi)
check("e5 DeepSeek FAR@0.40", M["e5"].at["B7_judge_deepseek", "FAR@0.40"]); check("e5 SEV FAR@0.40", M["e5"].at["SEV", "FAR@0.40"])
check("e5 Δ SEV-DeepSeek FAR", delta("e5", "B7_judge_deepseek", "FAR").delta)
check("e5 DeepSeek FAR", M["e5"].at["B7_judge_deepseek", "FAR"]); check("e5 DeepSeek HRR", M["e5"].at["B7_judge_deepseek", "HRR"])
check("e7 Δ SEV-DeepSeek FAR@0.40", delta("e7", "B7_judge_deepseek", "FAR@0.40").delta)
for b in ("B7_judge_qwen", "B7_judge_deepseek"):  # ends of the AURC range quoted for the 7-8B judges
    check(f"e5 Δ SEV-{b} AURC", delta("e5", b, "AURC").delta)
check("e7 Δ SEV-ENC AURC", delta("e7", "B5_encoder_frozen_head", "AURC").delta)
check("e7 Δ SEV-ENC J", delta("e7", "B5_encoder_frozen_head", "J(5,5)").delta)
check("e5 ENC-FT AURC", M["e5"].at["B5_encoder_finetuned", "AURC"]); check("e5 ENC-FT MCC", M["e5"].at["B5_encoder_finetuned", "MCC"])
# fine-tuned UniXcoder on the unseen projects (notebook 16) and the break-even thresholds
d = delta("e7", "B5_encoder_finetuned", "HRR")
check("e7 Δ SEV-ENC-FT review", d.delta); check("  lo", d.lo); check("  hi", d.hi)
check("e7 ENC-FT review", M["e7"].at["B5_encoder_finetuned", "HRR"]); check("e7 SEV review", M["e7"].at["SEV", "HRR"])
check("e7 ENC-FT reviews", M["e7"].at["B5_encoder_finetuned", "HR"], ("int",)); check("e7 SEV reviews", M["e7"].at["SEV", "HR"], ("int",))
check("e7 reviews avoided", M["e7"].at["B5_encoder_finetuned", "HR"] - M["e7"].at["SEV", "HR"], ("int",))
check("e7 relative review reduction", (M["e7"].at["B5_encoder_finetuned", "HR"] - M["e7"].at["SEV", "HR"]) / M["e7"].at["B5_encoder_finetuned", "HR"])
for k in ("FAR@0.40", "AURC", "MCC"):
    check(f"e7 ENC-FT {k}", M["e7"].at["B5_encoder_finetuned", k]); check(f"e7 SEV {k}", M["e7"].at["SEV", k])
check("e7 ENC-FT FAR", M["e7"].at["B5_encoder_finetuned", "FAR"])
check("e7 ENC-FT J", M["e7"].at["B5_encoder_finetuned", "J(5,5)"]); check("e7 SEV J", M["e7"].at["SEV", "J(5,5)"])
for p in ("e5", "e7"):
    pf, sv = M[p].loc["PF"], M[p].loc["SEV"]
    for lab, v in (("ΔFA", pf.FA - sv.FA), ("ΔFR", pf.FR - sv.FR), ("ΔHR", sv.HR - pf.HR)):
        check(f"{p} break-even {lab}", v, ("int",))
    check(f"{p} equal-cost break-even", (sv.HR - pf.HR) / ((pf.FA - sv.FA) + (pf.FR - sv.FR)), ("2",))
import json
ri = json.loads((ROOT / "results/advanced_comparisons/B5_encoder_finetuned/RUN_INFO.json").read_text())["e7_run"]
check("retrain decision agreement", ri["e5_recheck_decision_agreement"]); check("retrain max |Δp|", ri["e5_recheck_max_abs_diff"])
E6 = pd.read_csv(R / "EXP-E6-CONF/metrics.csv")
nb = E6[E6.method == "PF"]
check("E6 oracles", nb.n.sum(), ("int",)); check("E6 invalid", nb.n_invalid.sum(), ("int",))
check("E6 SEV FA total", E6[E6.method == "SEV"].FA.sum(), ("int",))
check("E6 SEV review on new bugs", E6[(E6.method == "SEV") & E6.population.str.contains("not in")].HRR.iloc[0])
print(f"\n{n - len(fails)}/{n} checks passed")
sys.exit(1 if fails else 0)
