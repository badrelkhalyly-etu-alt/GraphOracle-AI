"""SmartBank demonstration metrics (independent educational demonstration - not part of the scientific benchmark).

The research endpoint definitions are copied verbatim from the GraphOracle-AI repository,
campaign/experiments/exp_e6_confirmatory.py (aurc, far_at, mcc, metrics; commit c1d38cf), so that SmartBank numbers
use exactly the same formulas. Nothing here is used by the model: these functions only read the bridge output.

Conventions:  y = 1 if the reference label is VALID (derived from the correct implementation, evaluation only);
red = the oracle fails or errors on the implementation under test; h = SEV verdict (1 VALID, 0 INVALID, NaN abstain).
HUMAN_REVIEW is never counted as a correct prediction or as an automatic bug detection.
"""
from __future__ import annotations

import math

import numpy as np


# ------------------------------------------------------------- verbatim research definitions
def aurc(p, yy):
    conf = np.maximum(p, 1 - p); o = np.argsort(-conf, kind="stable")
    err = ((p[o] >= .5).astype(int) != yy[o]).astype(float)
    return float(np.mean(np.cumsum(err) / np.arange(1, len(err) + 1)))


def far_at(p, yy, c=0.40):
    conf = np.maximum(p, 1 - p); k = int(round(c * len(p))); o = np.argsort(-conf, kind="stable")[:k]
    return float(np.sum((p[o] >= .5) & (yy[o] == 0)) / max(1, (yy == 0).sum()))


def mcc(pred_valid, yy):
    tp = np.sum((pred_valid == 0) & (yy == 0)); fp = np.sum((pred_valid == 0) & (yy == 1))
    fn = np.sum((pred_valid == 1) & (yy == 0)); tn = np.sum((pred_valid == 1) & (yy == 1))
    den = np.sqrt(float((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn)))
    return float((tp * tn - fp * fn) / den) if den else 0.0


def research_metrics(h, p, yy, red):
    fa = np.sum((h == 1) & (yy == 0)); fr = np.sum((h == 0) & (yy == 1)); rv = red & (yy == 1)
    m = {"FAR": fa / max(1, (yy == 0).sum()), "FRR": fr / max(1, (yy == 1).sum()), "HRR": float(np.isnan(h).mean()),
         "J(5,5)": (5 * fa + 5 * fr + np.isnan(h).sum()) / len(yy),
         "bugrev_kept": np.sum(rv & (h != 0)) / max(1, rv.sum()), "auto_bug_det": np.sum(rv & (h == 1)) / max(1, rv.sum()),
         "FA": int(fa), "FR": int(fr), "HR": int(np.isnan(h).sum())}
    pv = (p >= .5).astype(int) if p is not None else np.nan_to_num(h, nan=1).astype(int)
    m["MCC"] = mcc(pv, yy)
    if p is not None:
        m["AURC"] = aurc(p, yy); m["FAR@0.40"] = far_at(p, yy)
    return m


# ------------------------------------------------------------- SmartBank summary
def _f(x):
    if x is None:
        return None
    x = float(x)
    return None if math.isnan(x) else x


def summarize(results: list[dict]) -> dict:
    """All metrics for one bridge output; N/A (None) when a denominator is zero."""
    y = np.array([1 if r["ground_truth"]["label"] == "VALID" else 0 for r in results])
    red = np.array([r["junit_status_under_test"] in ("FAIL", "ERROR") for r in results])
    p = np.array([float(r["probability_valid"]) for r in results])
    h = np.array([1.0 if r["verdict"] == "VALID" else (0.0 if r["verdict"] == "INVALID" else np.nan) for r in results])
    n = len(y)
    acts = [r["action"] for r in results]
    sev = research_metrics(h, p, y, red)
    pf = research_metrics(np.where(red, 0.0, 1.0), None, y, red)
    decided = ~np.isnan(h)
    wrong = decided & (h != y)
    pv = (p >= .5).astype(int)
    tp = int(np.sum((pv == 0) & (y == 0))); fp = int(np.sum((pv == 0) & (y == 1)))
    fn = int(np.sum((pv == 1) & (y == 0))); tn = int(np.sum((pv == 1) & (y == 1)))
    prec = tp / (tp + fp) if tp + fp else float("nan"); rec = tp / (tp + fn) if tp + fn else float("nan")
    f1 = 2 * prec * rec / (prec + rec) if (prec == prec and rec == rec and prec + rec) else float("nan")
    tpr = rec; tnr = tn / (tn + fp) if tn + fp else float("nan")
    rv = red & (y == 1)
    cells = {}
    for r in results:
        c = r["ground_truth"]["cell"]; cells.setdefault(c, {a: 0 for a in ("ACCEPT", "REJECT", "BUG_FINDING", "HUMAN_REVIEW")})
        cells[c][r["action"]] += 1
    return {
        "label": "Independent educational demonstration - not part of the original scientific benchmark.",
        "n_assertions": n, "n_valid": int(y.sum()), "n_invalid": int(n - y.sum()),
        "n_bug_revealing_valid": int(rv.sum()),
        "junit": {"PASS": int(sum(r["junit_status_under_test"] == "PASS" for r in results)),
                  "FAIL": int(sum(r["junit_status_under_test"] == "FAIL" for r in results)),
                  "ERROR": int(sum(r["junit_status_under_test"] == "ERROR" for r in results))},
        "actions": {a: acts.count(a) for a in ("ACCEPT", "REJECT", "BUG_FINDING", "HUMAN_REVIEW")},
        "selective": {"decision_coverage": _f(decided.mean()) if n else None, "HRR": _f(np.isnan(h).mean()) if n else None,
                      "decided": int(decided.sum()), "wrong_among_decided": int(wrong.sum()),
                      "selective_risk": _f(wrong.sum() / decided.sum()) if decided.sum() else None},
        "sev_operational": {k: (_f(v) if not isinstance(v, int) else v) for k, v in sev.items()
                            if k in ("FAR", "FRR", "HRR", "J(5,5)", "bugrev_kept", "auto_bug_det", "FA", "FR", "HR")},
        "sev_full_coverage": {"MCC_invalid_positive": _f(sev["MCC"]), "AURC": _f(sev["AURC"]), "FAR@0.40": _f(sev["FAR@0.40"]),
                              "accuracy": _f(np.mean(pv == y)) if n else None, "precision_invalid": _f(prec),
                              "recall_invalid": _f(rec), "F1_invalid": _f(f1), "balanced_accuracy": _f(0.5 * (tpr + tnr)),
                              "confusion_p>=0.5": {"TP_invalid": tp, "FP": fp, "FN": fn, "TN": tn}},
        "pass_fail_baseline": {k: (_f(v) if not isinstance(v, int) else v) for k, v in pf.items()
                               if k in ("FAR", "FRR", "J(5,5)", "bugrev_kept", "MCC", "FA", "FR")},
        "reference_cell_x_action": cells,
    }
