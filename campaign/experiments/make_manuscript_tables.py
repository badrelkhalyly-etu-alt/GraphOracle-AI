#!/usr/bin/env python3
"""Generate the main comparative table and the superiority matrix of the article directly from
campaign/results/BENCH-{e5,e7}/{metrics.csv, SUPERIORITY_MATRIX.csv}. Output directory: $GO_MANUSCRIPT_DIR
(default ../graphoracle-paper). Nothing is typed by hand: every cell is read from the benchmark outputs."""
import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(os.environ.get("GO_MANUSCRIPT_DIR", ROOT.parent / "graphoracle-paper"))
R = ROOT / "campaign/results"
ROWS = [("PF", "Pass/fail filtering"), ("PF+R", "Pass/fail + review of failures"),
        ("CV", "GraphOracle-AI, concatenated"), ("LFV", "GraphOracle-AI, late fusion"),
        ("SEV", "\\textbf{GraphOracle-AI (SEV)}"),
        ("B5_encoder_frozen_head", "UniXcoder + head"), ("B5_encoder_finetuned", "UniXcoder fine-tuned"),
        ("B6_nli", "DeBERTa-v3 NLI"), ("B7_judge_qwen_small_cpu", "Qwen2.5-Coder-1.5B judge"),
        ("B7_judge_qwen", "Qwen2.5-Coder-7B judge"), ("B7_judge_deepseek", "DeepSeek-Coder-6.7B judge"),
        ("B7_judge_granite", "Granite-8B-Code judge")]
MATRIX_ROWS = [("PF", "Pass/fail"), ("COV", "Coverage filter"), ("MUT", "Mutation filter"), ("PF+R", "Pass/fail + review"),
               ("B5_encoder_frozen_head", "UniXcoder + head"), ("B5_encoder_finetuned", "UniXcoder fine-tuned"),
               ("B6_nli", "DeBERTa-v3 NLI"), ("B7_judge_qwen_small_cpu", "Qwen-1.5B judge"),
               ("B7_judge_qwen", "Qwen-7B judge"), ("B7_judge_deepseek", "DeepSeek-6.7B judge"),
               ("B7_judge_granite", "Granite-8B judge")]
EPS = ["FAR@0.40", "FAR", "FRR", "HRR", "J(5,5)", "AURC", "MCC"]


def fmt(v, nd=3):
    return "--" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{v:.{nd}f}".replace("0.", ".", 1) if abs(v) < 1 else f"{v:.2f}"


def metrics(pop):
    M = pd.read_csv(R / f"BENCH-{pop}/metrics.csv")
    return M[M.slice == "all"].set_index("method")


def main_table():
    A, B = metrics("e5"), metrics("e7")
    lines = []
    for key, lab in ROWS:
        cells = []
        for M in (A, B):
            if key not in M.index:
                cells.append(["n.e."] + [""] * 6); continue
            r = M.loc[key]
            mcc = r.MCC if key not in ("PF+R",) else np.nan
            cells.append([fmt(mcc), fmt(r.get("AURC")), fmt(r.get("FAR@0.40")), fmt(r.FAR), fmt(r.FRR), fmt(r.HRR),
                          f"{r.bugrev_kept:.2f}".rstrip("0").rstrip(".") if r.bugrev_kept not in (0, 1) else f"{int(r.bugrev_kept)}"])
        a, b = cells
        if a[0] == "n.e.":
            a = ["\\multicolumn{7}{c}{not evaluated}"]
        if b[0] == "n.e.":
            b = ["\\multicolumn{7}{c}{not evaluated}"]
        lines.append(f"{lab} & " + " & ".join(a) + " & & " + " & ".join(b) + " \\\\")
        if key in ("PF+R", "SEV"):
            lines.append("\\midrule")
    (OUT / "tab_main_rows.tex").write_text("\n".join(lines) + "\n")


def symbol(v):
    return {"A superior": "$\\blacktriangle$", "A inferior": "$\\triangledown$",
            "inconclusive": "$\\circ$", "significant below margin": "$\\circ$"}.get(v, "--")


def matrix():
    out = []
    S = {p: pd.read_csv(R / f"BENCH-{p}/SUPERIORITY_MATRIX.csv") for p in ("e5", "e7")}
    for key, lab in MATRIX_ROWS:
        row = [lab]
        for p in ("e5", "e7"):
            s = S[p][(S[p].A == "SEV") & (S[p].B == key)].set_index("endpoint")
            for e in EPS:
                row.append(symbol(s.verdict[e]) if (len(s) and e in s.index) else "--")
        out.append(" & ".join(row[:8]) + " & & " + " & ".join(row[8:]) + " \\\\")
    (OUT / "tab_matrix_rows.tex").write_text("\n".join(out) + "\n")


def llm_table():
    M = pd.read_csv(R / "EXP-E6-CONF/metrics.csv")
    pops = [("E6-conf (Cli, Csv, Codec; bugs not in corpus I)", "CLI--CSV--Codec, new bugs"),
            ("E6-conf overlap (bugs also in corpus I)", "CLI--CSV--Codec, shared bugs"),
            ("E6-dev (Lang, Math; development data)", "Lang--Math (development side)")]
    out = []
    for key, lab in pops:
        s = M[M.population == key].set_index("method")
        r0 = s.loc["PF"]
        out.append(f"\\multicolumn{{7}}{{@{{}}l}}{{\\emph{{{lab}}}: {int(r0.n)} oracles, {int(r0.n_invalid)} invalid, "
                   f"{int(r0.n_bug_revealing)} bug-revealing, {int(r0.n_bugs)} bugs}} \\\\")
        for m, ml in (("PF", "Pass/fail"), ("CV", "Concatenated"), ("LFV", "Late fusion"), ("SEV", "SEV")):
            r = s.loc[m]
            out.append(f"\\quad {ml} & {int(r.FA)} & {fmt(r.FAR)} & {int(r.FR)} & {fmt(r.HRR)} & "
                       f"{int(round(r.bugrev_kept * r0.n_bug_revealing))}/{int(r0.n_bug_revealing)} & {fmt(r.MCC)} \\\\")
    (OUT / "tab_llm_rows.tex").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    main_table(); matrix(); llm_table()
    print((OUT / "tab_llm_rows.tex").read_text())
    print((OUT / "tab_main_rows.tex").read_text()); print((OUT / "tab_matrix_rows.tex").read_text())
