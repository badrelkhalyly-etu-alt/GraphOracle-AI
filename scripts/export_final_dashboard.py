#!/usr/bin/env python3
"""Export the measured final-campaign results for the web platform (frontend/public/demo/final_results.json).
Only stored experiment outputs are exported; nothing is computed or invented here."""
import datetime, json
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
F1 = ROOT / "campaign/results/BENCH-e5"; F2 = ROOT / "campaign/results/BENCH-e7"
C = ROOT / "campaign/results/EXP-S4-01"; G = ROOT / "campaign/results/EXP-F-02"
def rec(df): return json.loads(df.to_json(orient="records"))
out = {"generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat() + "Z",
       "provenance": "campaign/results/BENCH-e5, BENCH-e7, EXP-S4-01, EXP-F-02 (frozen models, two confirmatory corpora)",
       "corpora": {"Commons cross-project benchmark (CLI, CSV, Codec)": {"metrics": rec(pd.read_csv(F1 / "metrics.csv")),
                                                   "superiority": rec(pd.read_csv(F1 / "SUPERIORITY_MATRIX.csv")),
                                                   "summary": json.loads((F1 / "summary.json").read_text())},
                   "Unseen-ecosystem validation (Gson, Jackson-Core, Compress)": {"metrics": rec(pd.read_csv(F2 / "metrics.csv")),
                                                   "superiority": rec(pd.read_csv(F2 / "SUPERIORITY_MATRIX.csv")),
                                                   "summary": json.loads((F2 / "summary.json").read_text())}},
       "policy_counts": rec(pd.read_csv(C / "policy_counts.csv")),
       "break_even": rec(pd.read_csv(C / "break_even.csv")),
       "cost_ci": rec(pd.read_csv(C / "cost_difference_ci.csv")),
       "genuine": rec(pd.read_csv(G / "genuine_summary.csv")),
       "genuine_invalid": rec(pd.read_csv(G / "genuine_invalid_oracles.csv"))}
p = ROOT / "frontend/public/demo/final_results.json"; p.write_text(json.dumps(out, indent=1))
print(p, p.stat().st_size, "bytes")
