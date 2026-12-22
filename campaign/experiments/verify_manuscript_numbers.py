#!/usr/bin/env python3
"""Checks that numbers printed in the (external) manuscript equal the stored experimental outputs of the confirmatory
benchmarks (BENCH-e5, BENCH-e7), the development cycles and the cost analysis. The manuscript is not part of this
repository: set GO_MANUSCRIPT_DIR (default ../graphoracle-paper). Exits 1 if any checked number is missing."""
import json
import os
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
MAN = Path(os.environ.get("GO_MANUSCRIPT_DIR", ROOT.parent / "graphoracle-paper"))
TEX = "\n".join(p.read_text() for p in sorted(MAN.glob("acc_*.tex")))
R = ROOT / "campaign/results"
fails, n = [], 0


def check(label, value, fmt="{:.3f}"):
    global n
    n += 1
    s = fmt.format(value)
    ok = s in TEX
    print(("OK  " if ok else "MISS"), label, s)
    if not ok:
        fails.append((label, s))


for pop in ("e5", "e7"):
    T = pd.read_csv(R / f"BENCH-{pop}/metrics.csv")
    A = T[T.slice == "all"].set_index("method")
    for m in ("PF", "CV", "LFV", "SEV", "RAC-SEV", "B5_encoder_frozen_head", "B6_nli", "B7_judge_qwen_small_cpu"):
        if m not in A.index:
            continue
        for c in ("MCC", "FAR", "FRR", "HRR", "AURC", "FAR@0.40"):
            v = A.at[m, c]
            if pd.notna(v) and v != 0 and v != 1:
                check(f"{pop} {m} {c}", v)
    B = pd.read_csv(R / f"BENCH-{pop}/paired_bootstrap_holm.csv")
    for (a, b, e) in [("SEV", "PF", "FAR"), ("SEV", "PF", "FRR"), ("SEV", "CV", "HRR"), ("SEV", "B5_encoder_frozen_head", "HRR"),
                      ("SEV", "B6_nli", "AURC"), ("SEV", "B6_nli", "HRR"), ("SEV", "B7_judge_qwen_small_cpu", "FAR@0.40")]:
        r = B[(B.A == a) & (B.B == b) & (B.endpoint == e)]
        if len(r):
            check(f"{pop} Δ {a}-{b} {e}", r.iloc[0].delta)
C = pd.read_csv(R / "EXP-S4-01/cost_difference_ci.csv")
for _, r in C[(C.a == "SEV-tau") & (C.b == "PF")].iterrows():
    check(f"ΔJ SEV-PF {r['costs (c_HR=1)']}", r.dJ_per_oracle, "{:.2f}")
d = json.loads((R / "EXP-C1-03/paired_SEV+RAC_vs_SEV_all_repeats.json").read_text())
check("dev RAC AURC delta", -d["AURC"]["delta"])
check("dev RAC AUC_red delta", d["AUC_red"]["delta"])
G = pd.read_csv(R / "EXP-F-02/genuine_summary.csv")
for _, r in G.iterrows():
    if r.method in ("CV", "LFV", "SEV"):
        check(f"genuine {r.population} {r.method} HRR", r.HRR, "{:.2f}")
print(f"\n{n - len(fails)}/{n} numbers found in the manuscript")
sys.exit(1 if fails else 0)
