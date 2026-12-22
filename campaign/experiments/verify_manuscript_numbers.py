#!/usr/bin/env python3
"""Checks that the numbers printed in the manuscript equal the stored experimental outputs (EXP-F-01, EXP-F-02,
EXP-S4-01, EXP-S4-02). Prints every check; exits 1 if any number in the paper disagrees with the outputs."""
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
import os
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


T = pd.read_csv(R / "EXP-F-01/metrics_by_method_and_project.csv")
A = T[T.slice == "E5 all"].set_index("method")
for m in ("PF", "CV", "LFV", "SEV"):
    for c in ("MCC", "FAR", "FRR"):
        check(f"E5 {m} {c}", A.at[m, c])
for m in ("CV", "LFV", "SEV"):
    for c in ("balanced_accuracy", "invalid_F1", "brier", "AURC", "FAR@0.40", "HRR", "auto_bug_detection"):
        check(f"E5 {m} {c}", A.at[m, c])
B = pd.read_csv(R / "EXP-F-01/paired_bootstrap_holm.csv")
for (a, b, e) in [("SEV", "PF", "FAR"), ("SEV", "PF", "FRR"), ("SEV", "PF", "MCC"), ("SEV", "PF", "invalid_F1"),
                  ("SEV", "CV", "FAR@0.40"), ("SEV", "CV", "AURC")]:
    r = B[(B.A == a) & (B.B == b) & (B.endpoint == e)].iloc[0]
    check(f"Δ {a}-{b} {e}", r.delta, "{:.3f}" if abs(r.delta) >= 0.01 else "{:.3f}")
    check(f"CI lo {a}-{b} {e}", r.lo); check(f"CI hi {a}-{b} {e}", r.hi)
for e, p in [("FAR", None), ("FRR", None), ("MCC", None), ("invalid_F1", None)]:
    r = B[(B.A == "SEV") & (B.B == "PF") & (B.endpoint == e)].iloc[0]
    check(f"Holm p SEV-PF {e}", r.p_holm, "{:.3f}")
C = pd.read_csv(R / "EXP-S4-01/cost_difference_ci.csv")
for _, r in C[(C.a == "SEV-tau") & (C.b == "PF")].iterrows():
    check(f"ΔJ SEV-PF {r['costs (c_HR=1)']}", r.dJ_per_oracle, "{:.2f}")
S = pd.read_csv(R / "EXP-S4-02/summary.csv")
S = S[S.tag == "seed"].groupby("method")[["AURC", "FAR40", "brier"]].agg(["mean", "std"])
for m in ("CV", "LFV", "SEV"):
    check(f"seed AURC {m}", S.loc[m, ("AURC", "mean")])
    check(f"seed FAR40 {m}", S.loc[m, ("FAR40", "mean")])
G = pd.read_csv(R / "EXP-F-02/genuine_summary.csv")
for _, r in G.iterrows():
    if r.method in ("CV", "LFV", "SEV"):
        check(f"genuine {r.population} {r.method} HRR", r.HRR, "{:.2f}")
print(f"\n{n - len(fails)}/{n} numbers found in the manuscript")
sys.exit(1 if fails else 0)
