#!/usr/bin/env python3
"""Head-to-head comparison of the recommended verifier (SEV) against the two UniXcoder competitors.

  python campaign/experiments/unixcoder_head_to_head.py [--bootstrap 2000]

Competitors (microsoft/unixcoder-base, results/advanced_comparisons/):
  B5_encoder_frozen_head  frozen UniXcoder embeddings + logistic head trained on the development benchmark
  B5_encoder_finetuned    UniXcoder fine-tuned end-to-end on the development benchmark (A100)

Populations: e5 (Commons CLI/CSV/Codec) and e7 (Gson/Jackson-Core/Compress). A competitor/population cell
is evaluated only when its prediction file exists with a valid RUN_INFO.json; otherwise it is reported as
"not evaluated" (never imputed).

The metric definitions, the bug-cluster bootstrap (seed 20261221, same resampling sequence), the Holm
correction within each (A, B) pair and the pre-registered margins are exactly those of
exp_confirmatory_benchmark.py, so every delta reproduces campaign/results/BENCH-<pop>/paired_bootstrap_holm.csv.
The script checks this and fails loudly on any mismatch. Nothing is tuned here: all thresholds are frozen.

Output: campaign/results/UNIXCODER-H2H/{metrics.csv, paired_bootstrap_holm.csv, status.json}
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "campaign/experiments"), str(ROOT / "java-analyzer"), str(ROOT / "decision-engine")]
from fusionlib import decide  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--bootstrap", type=int, default=2000)
ap.add_argument("--no-check", action="store_true", help="skip the cross-check against BENCH-<pop>")
A = ap.parse_args()

OUT = ROOT / "campaign/results/UNIXCODER-H2H"; OUT.mkdir(parents=True, exist_ok=True)
F3 = json.loads((ROOT / "campaign/models/FROZEN_S3.json").read_text())["candidate_S3"]
SRC = {"e5": ROOT / "campaign/results/EXP-E5-RAC/e5_predictions_with_rac.csv.gz",
       "e7": ROOT / "campaign/results/EXP-E7-00/e7_predictions.csv.gz"}
NAMES = {"e5": "Commons cross-project benchmark (CLI, CSV, Codec)",
         "e7": "Unseen-ecosystem validation (Gson, Jackson-Core, Compress)"}
COMP = {"B5_encoder_frozen_head": "UniXcoder (frozen + head)", "B5_encoder_finetuned": "UniXcoder (fine-tuned)"}
ENDP = {"FAR@0.40": -1, "FAR": -1, "FRR": -1, "HRR": -1, "J(5,5)": -1, "AURC": -1, "MCC": +1}
MARGIN = {"FAR@0.40": .02, "FAR": .02, "FRR": .02, "HRR": .05, "J(5,5)": .10, "AURC": .01, "MCC": .05}
# Secondary (descriptive) family, Holm-corrected separately so the registered 7-endpoint family is unchanged.
SECOND = {"J(5,5)@budget": -1, "bugrev_kept": +1, "bugrev_kept@budget": +1}
MARGIN.update({"J(5,5)@budget": .10, "bugrev_kept": .02, "bugrev_kept@budget": .02})


def cohen_h(a, b):
    """Cohen's h effect size for two proportions (|h| 0.2 small, 0.5 medium, 0.8 large)."""
    return 2 * np.arcsin(np.sqrt(np.clip(a, 0, 1))) - 2 * np.arcsin(np.sqrt(np.clip(b, 0, 1)))


def aurc(p, yy):
    conf = np.maximum(p, 1 - p); o = np.argsort(-conf, kind="stable")
    err = ((p[o] >= .5).astype(int) != yy[o]).astype(float)
    return float(np.mean(np.cumsum(err) / np.arange(1, len(err) + 1)))


def far_at(p, yy, c=0.40):
    conf = np.maximum(p, 1 - p); k = int(round(c * len(p))); o = np.argsort(-conf, kind="stable")[:k]
    return float(np.sum((p[o] >= .5) & (yy[o] == 0)) / max(1, (yy == 0).sum()))


def mcc(pred, yy):
    tp = np.sum((pred == 0) & (yy == 0)); fp = np.sum((pred == 0) & (yy == 1))
    fn = np.sum((pred == 1) & (yy == 0)); tn = np.sum((pred == 1) & (yy == 1))
    den = np.sqrt(float((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn)))
    return (tp * tn - fp * fn) / den if den else 0.0


def run(pop, rng):
    D = pd.read_csv(SRC[pop])
    y = D.y.values; red = D.exec_buggy.isin(["F", "E"]).values; bug = D.bug.values; N = len(y)
    P = {"SEV": D.p_S3_candidate.values}
    H = {"SEV": decide("classwise", P["SEV"], (F3["tau_V"], F3["tau_I"]))}
    status = {"SEV": "frozen, scored once"}
    for tag in COMP:
        f = ROOT / "results/advanced_comparisons" / tag / f"{pop}_predictions.csv"; ri = f.parent / "RUN_INFO.json"
        if not (f.exists() and ri.exists()):
            status[tag] = "not evaluated (no prediction file for this population)"; continue
        info = json.loads(ri.read_text())
        if info.get("backend") != "hf" or info.get("limited_debug_run"):
            status[tag] = "refused (mock or debug run)"; continue
        C = pd.read_csv(f).set_index("instance_id").reindex(D.instance_id)
        if C.p_valid.isna().any():
            raise SystemExit(f"{tag}/{pop}: {int(C.p_valid.isna().sum())} instances without a prediction")
        P[tag] = C.p_valid.values.astype(float)
        H[tag] = C.decision.map({"ACCEPT": 1.0, "REJECT": 0.0}).astype(float).values
        dev_ = (info.get("e7_run") or {}).get("gpu") if pop == "e7" and tag == "B5_encoder_finetuned" else info.get("gpu")
        status[tag] = f"executed ({info.get('model_id')}, {dev_ or 'CPU'})"

    b_review = int(np.isnan(H["SEV"]).sum())          # SEV's own review budget, imposed on every competitor

    def budget(p, b):
        conf = np.maximum(p, 1 - p); out = (p >= .5).astype(float)
        if b > 0:
            out[np.argsort(conf, kind="stable")[:b]] = np.nan
        return out

    def metrics(k, s):
        yy, rr, h = y[s], red[s], H[k][s]
        fa = np.sum((h == 1) & (yy == 0)); fr = np.sum((h == 0) & (yy == 1)); hr = np.sum(np.isnan(h)); rv = rr & (yy == 1)
        p = P[k][s]
        return {"FAR": fa / max(1, (yy == 0).sum()), "FRR": fr / max(1, (yy == 1).sum()), "HRR": hr / len(yy),
                "FA": int(fa), "FR": int(fr), "HR": int(hr), "J(5,5)": (5 * fa + 5 * fr + hr) / len(yy),
                "bugrev_kept": np.sum(rv & (h != 0)) / max(1, rv.sum()), "bugrev_lost": int(np.sum(rv & (h == 0))),
                "MCC": mcc((p >= .5).astype(int), yy), "AURC": aurc(p, yy), "FAR@0.40": far_at(p, yy),
                **budget_metrics(k, s)}

    def budget_metrics(k, s):
        """Matched human-review budget: SEV keeps its frozen decisions; a competitor sends to review exactly as
        many oracles as SEV (its least confident ones, scaled to the resample size) and decides the rest at 0.5."""
        yy, rr = y[s], red[s]; rv = rr & (yy == 1)
        hb = H[k][s] if k == "SEV" else budget(P[k][s], int(round(b_review * len(yy) / N)))
        fa = np.sum((hb == 1) & (yy == 0)); fr = np.sum((hb == 0) & (yy == 1)); hr = np.sum(np.isnan(hb))
        return {"FA@budget": int(fa), "FR@budget": int(fr), "HR@budget": int(hr),
                "J(5,5)@budget": (5 * fa + 5 * fr + hr) / len(yy),
                "bugrev_kept@budget": np.sum(rv & (hb != 0)) / max(1, rv.sum())}

    rows = [{"population": NAMES[pop], "method": COMP.get(k, k), "n": N, **metrics(k, np.arange(N))} for k in H]
    ub = np.unique(bug); idx = {b: np.where(bug == b)[0] for b in ub}
    samples = [np.concatenate([idx[b] for b in rng.choice(ub, len(ub))]) for _ in range(A.bootstrap)]
    boots = []
    for tag in [t for t in COMP if t in H]:
        ms = [metrics("SEV", s) for s in samples]; mc = [metrics(tag, s) for s in samples]
        m0s, m0c = metrics("SEV", np.arange(N)), metrics(tag, np.arange(N))
        for fam, E in (("registered", ENDP), ("secondary", SECOND)):
          for e, sign in E.items():
            ds = np.array([a[e] - b[e] for a, b in zip(ms, mc)])
            p = min(1.0, 2 * min((1 + np.sum(ds <= 0)) / (len(ds) + 1), (1 + np.sum(ds >= 0)) / (len(ds) + 1)))
            prop = e in ("FAR", "FRR", "HRR", "FAR@0.40", "bugrev_kept", "bugrev_kept@budget")
            boots.append({"population": pop, "family": fam, "A": "SEV", "B": tag, "endpoint": e,
                          "better_if": "lower" if sign < 0 else "higher",
                          "cohen_h": cohen_h(m0s[e], m0c[e]) if prop else np.nan,
                          "SEV": m0s[e], "UniXcoder": m0c[e], "delta": m0s[e] - m0c[e],
                          "lo": np.percentile(ds, 2.5), "hi": np.percentile(ds, 97.5), "p_boot": p, "margin": MARGIN[e]})
    return rows, boots, status


rows, boots, status = [], [], {}
for pop in ("e5", "e7"):
    r, b, s = run(pop, np.random.default_rng(20261221)); rows += r; boots += b; status[pop] = s
BT = pd.DataFrame(boots); BT["p_holm"] = np.nan
for _, g in BT.groupby(["population", "family", "A", "B"]):
    o = g.p_boot.sort_values().index; run_ = 0.0
    for r_, i in enumerate(o):
        run_ = max(run_, min(1.0, (len(o) - r_) * BT.at[i, "p_boot"])); BT.at[i, "p_holm"] = run_


def verdict(r):
    fav = (r.hi < 0) if r.better_if == "lower" else (r.lo > 0)
    unfav = (r.lo > 0) if r.better_if == "lower" else (r.hi < 0)
    big = abs(r.delta) >= r.margin
    if fav and r.p_holm < .05 and big:
        return "SEV superior"
    if unfav and r.p_holm < .05 and big:
        return "SEV inferior"
    if (fav or unfav) and r.p_holm < .05:
        return "significant, below margin"
    return "inconclusive"


BT["verdict"] = BT.apply(verdict, axis=1)
BT["competitor"] = BT.B.map(COMP)

if not A.no_check and A.bootstrap == 2000:     # the registered benchmark used B = 2000
    bad = []
    for pop in ("e5", "e7"):
        ref = pd.read_csv(ROOT / f"campaign/results/BENCH-{pop}/paired_bootstrap_holm.csv")
        ref = ref[ref.A == "SEV"].set_index(["B", "endpoint"])
        for _, r in BT[(BT.population == pop) & (BT.family == "registered")].iterrows():
            if (r.B, r.endpoint) not in ref.index:      # cell not in the registered benchmark (new evaluation)
                continue
            q = ref.loc[(r.B, r.endpoint)]
            for c in ("delta", "lo", "hi", "p_boot", "p_holm"):
                if not np.isclose(r[c], q[c], atol=1e-12):
                    bad.append((pop, r.B, r.endpoint, c, r[c], q[c]))
    if bad:
        raise SystemExit(f"mismatch with the registered benchmark: {bad[:5]}")
    print("cross-check: every SEV-vs-UniXcoder cell already in campaign/results/BENCH-<pop> is reproduced exactly")

pd.DataFrame(rows).to_csv(OUT / "metrics.csv", index=False)
BT.to_csv(OUT / "paired_bootstrap_holm.csv", index=False)
json.dump({"bootstrap": A.bootstrap, "seed": 20261221, "status": status}, open(OUT / "status.json", "w"), indent=1)
print(json.dumps(status, indent=1))
