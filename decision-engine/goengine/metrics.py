"""Evaluation metrics (definitions in docs/methodology/metrics.md).

Notation: y_i in {1=VALID, 0=INVALID}; prediction yhat_i in {1, 0, ABSTAIN(nan)};
D = {i : yhat_i != ABSTAIN} (decided set), n = number of instances.
"""
from __future__ import annotations

import numpy as np


def _arr(x):
    return np.asarray(x, dtype=float)


def selective_metrics(y, yhat) -> dict:
    y, yhat = _arr(y), _arr(yhat)
    n = len(y)
    D = ~np.isnan(yhat)
    nd = int(D.sum())
    yd, pd = y[D], yhat[D]
    err = int((yd != pd).sum())
    out = {"n": n, "n_decided": nd,
           "decision_coverage": nd / n if n else np.nan,
           "human_review_rate": 1 - nd / n if n else np.nan,
           "selective_risk": err / nd if nd else np.nan,
           "accuracy_decided": 1 - err / nd if nd else np.nan,
           "accuracy_effective": float(((yhat == y) & D).sum() / n) if n else np.nan}
    # per-verdict precision / recall on decided instances
    f1s = []
    for c, name in ((1, "valid"), (0, "invalid")):
        tp = int(((pd == c) & (yd == c)).sum())
        fp = int(((pd == c) & (yd != c)).sum())
        fn = int(((pd != c) & (yd == c)).sum())
        p = tp / (tp + fp) if tp + fp else 0.0
        r = tp / (tp + fn) if tp + fn else 0.0
        f = 2 * p * r / (p + r) if p + r else 0.0
        out[f"precision_{name}"], out[f"recall_{name}"], out[f"f1_{name}"] = p, r, f
        f1s.append(f)
    out["macro_f1"] = float(np.mean(f1s))
    # safety rates over ALL instances of the class (abstention = not accepted / not rejected)
    neg, pos = (y == 0), (y == 1)
    out["false_acceptance_rate"] = float(((yhat == 1) & neg).sum() / neg.sum()) if neg.sum() else np.nan
    out["false_rejection_rate"] = float(((yhat == 0) & pos).sum() / pos.sum()) if pos.sum() else np.nan
    out["confusion"] = {"VV": int(((pd == 1) & (yd == 1)).sum()), "VI": int(((pd == 0) & (yd == 1)).sum()),
                        "IV": int(((pd == 1) & (yd == 0)).sum()), "II": int(((pd == 0) & (yd == 0)).sum()),
                        "V_abstain": int((~D & pos).sum()), "I_abstain": int((~D & neg).sum())}
    return out


def brier(y, p) -> float:
    y, p = _arr(y), _arr(p)
    return float(np.mean((p - y) ** 2))


def ece(y, p, bins: int = 10) -> float:
    y, p = _arr(y), _arr(p)
    edges = np.linspace(0, 1, bins + 1)
    tot = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (p >= lo) & ((p < hi) | (hi == 1.0))
        if m.any():
            tot += m.mean() * abs(p[m].mean() - y[m].mean())
    return float(tot)


def risk_coverage(y, p):
    """Risk-coverage curve when abstaining on the least confident instances first."""
    y, p = _arr(y), _arr(p)
    conf = np.maximum(p, 1 - p)
    order = np.argsort(-conf, kind="stable")
    err = ((p >= 0.5).astype(int) != y)[order]
    k = np.arange(1, len(y) + 1)
    cov = k / len(y)
    risk = np.cumsum(err) / k
    return cov, risk


def aurc(y, p) -> float:
    cov, risk = risk_coverage(y, p)
    return float(np.mean(risk))


def risk_at_coverage(y, p, c: float) -> float:
    cov, risk = risk_coverage(y, p)
    i = max(0, int(np.ceil(c * len(cov))) - 1)
    return float(risk[i])


def bug_detection(bugs, exec_buggy, y, yhat) -> dict:
    """A bug is detected when at least one oracle that fails on the implementation under
    test is (correctly) VALID and the system decides VALID -> BUG_FINDING."""
    bugs = np.asarray(bugs)
    detectable, detected = set(), set()
    for b, e, t, h in zip(bugs, exec_buggy, y, yhat):
        if e in ("F", "E") and t == 1:
            detectable.add(b)
            if h == 1:
                detected.add(b)
    return {"bugs_detectable": len(detectable), "bugs_detected": len(detected),
            "bug_detection_rate": len(detected) / len(detectable) if detectable else np.nan}


def cluster_bootstrap(groups, fn, n_boot: int = 2000, seed: int = 0, alpha: float = 0.05):
    """Percentile CI of statistic fn(index_array) resampling whole bugs (clusters)."""
    rng = np.random.default_rng(seed)
    groups = np.asarray(groups)
    uniq = np.unique(groups)
    idx_by = {g: np.where(groups == g)[0] for g in uniq}
    stats = []
    for _ in range(n_boot):
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        idx = np.concatenate([idx_by[g] for g in pick])
        v = fn(idx)
        if v is not None and not np.isnan(v):
            stats.append(v)
    if not stats:
        return (np.nan, np.nan)
    return (float(np.quantile(stats, alpha / 2)), float(np.quantile(stats, 1 - alpha / 2)))
