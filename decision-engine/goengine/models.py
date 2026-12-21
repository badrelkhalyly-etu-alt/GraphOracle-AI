"""Verifier models (Tier 1) and conventional baselines.

Every probabilistic method is a logistic regression over a method-specific evidence
view, followed by Platt calibration fitted on a *separate* validation partition, and a
confidence threshold (abstention) also selected on validation only and then frozen.
"""
from __future__ import annotations

import math
import pickle
import time
from dataclasses import dataclass, field
from typing import Callable, Optional

import numpy as np
from scipy import sparse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from .features import Evidence, scalar_features, text_document

# evidence views: which groups each method may see
VIEWS = {
    "B5_text":   dict(text=True, req_text=True, groups=["requirement", "assertion"]),
    "B6_graph":  dict(text=False, req_text=False, groups=["graph"]),
    "B7_full":   dict(text=True, req_text=True, groups=["requirement", "assertion", "graph", "execution"]),
    "A1_noCFG":  dict(text=True, req_text=True, groups=["requirement", "assertion", "execution"]),
    "A2_noReq":  dict(text=True, req_text=False, groups=["assertion", "graph", "execution"]),
    "A3_noExec": dict(text=True, req_text=True, groups=["requirement", "assertion", "graph"]),
    "A4_noCalib": dict(text=True, req_text=True, groups=["requirement", "assertion", "graph", "execution"],
                       calibrate=False, abstain=False),
    "X_execOnly": dict(text=False, req_text=False, groups=["execution"]),
    # Priority-2 study: global CFG vs assertion-level slice vs slice + dependences
    "G3_slice":      dict(text=True, req_text=True, groups=["requirement", "assertion", "execution", "slice"]),
    "G4_sliceDeps":  dict(text=True, req_text=True, groups=["requirement", "assertion", "execution", "slice", "deps"]),
    "G5_globalSlice": dict(text=True, req_text=True, groups=["requirement", "assertion", "execution", "graph", "slice", "deps"]),
    # static views: usable when no execution of the code under test is possible
    # (external datasets without a build); trained on GO-D4J, applied cross-dataset
    "S_static":   dict(text=True, req_text=True, groups=["requirement", "assertion", "graph_struct"]),
    "C_graphAll": {"text": False, "req_text": False, "groups": ["graph", "slice", "deps"]},  # graph channel only (campaign S1)
    "S_static_noCFG": dict(text=True, req_text=True, groups=["requirement", "assertion"]),
}


def _sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


@dataclass
class ProbModel:
    view: str
    C: float = 1.0
    calibrate: bool = True
    abstain: bool = True
    target_risk: float = 0.10
    tfidf: Optional[TfidfVectorizer] = None
    scaler: Optional[StandardScaler] = None
    clf: Optional[LogisticRegression] = None
    cols: list[int] = field(default_factory=list)
    names: list[str] = field(default_factory=list)
    platt: tuple[float, float] = (1.0, 0.0)
    tau: float = 0.5
    fit_seconds: float = 0.0
    oof_logloss: float = float("nan")
    family: str = "lr_text"
    calib: str = "platt"          # none | platt | temperature | isotonic
    tau_rule: str = "point"       # point: OOF risk <= target ; bound: 95% upper bound <= target
    calibrators: dict = field(default_factory=dict)
    taus: dict = field(default_factory=dict)
    z_oof_stats: dict = field(default_factory=dict)
    selection: dict = field(default_factory=dict)
    x_mean: Optional[np.ndarray] = None

    # ---------------------------------------------------------------- features
    def _matrix(self, insts: list[dict], fit: bool):
        cfg = VIEWS[self.view]
        names, Xs, groups = scalar_features(insts)
        if fit:
            keep = [n for g in cfg["groups"] for n in groups.get(g, [])]
            self.cols = [names.index(n) for n in keep]
            self.names = keep
        Xs = Xs[:, self.cols] if self.cols else np.zeros((len(insts), 0))
        if fit:
            self.scaler = StandardScaler().fit(Xs) if Xs.shape[1] else None
        if self.scaler is not None:
            Xs = self.scaler.transform(Xs)
        mats = [sparse.csr_matrix(Xs)]
        if cfg["text"] and self.family == "lr_text":
            docs = [text_document(Evidence(i), with_requirement=cfg["req_text"]) for i in insts]
            if fit:
                self.tfidf = TfidfVectorizer(min_df=2, max_features=3000, ngram_range=(1, 2), sublinear_tf=True)
                self.tfidf.fit(docs)
            mats.append(self.tfidf.transform(docs))
        return sparse.hstack(mats).tocsr()

    # ---------------------------------------------------------------- training
    def fit(self, train: list[dict], y: np.ndarray, groups: np.ndarray, Cs=(0.1, 1.0, 10.0), inner_k: int = 4,
            seed: int = 0):
        """Nested, group-aware training.

        Inner grouped K-fold over the *training* components produces out-of-fold (OOF)
        decision values; they serve as the validation partition for (i) choosing C by
        log-loss, (ii) fitting Platt calibration, (iii) selecting the abstention threshold.
        The final classifier is then refitted on all training data with the chosen C.
        Nothing from the outer test fold is ever used.
        """
        t0 = time.time()
        cfg = VIEWS[self.view]
        self.calibrate = cfg.get("calibrate", True)
        self.abstain = cfg.get("abstain", True)
        y = np.asarray(y)
        groups = np.asarray(groups)
        ug = np.array(sorted(set(groups)))
        rng = np.random.default_rng(seed)
        rng.shuffle(ug)
        folds = [np.isin(groups, f) for f in np.array_split(ug, min(inner_k, len(ug)))]
        best = None
        cands = ([("lr_text", C) for C in Cs] if cfg["text"] else []) + [("lr_scalar", C) for C in Cs] + [("hgb", None)]
        if not VIEWS[self.view]["groups"]:
            cands = [c for c in cands if c[0] == "lr_text"]
        for fam, C in cands:
            self.family = fam
            z = np.full(len(y), np.nan)
            for vm in folds:
                tr = [x for x, m in zip(train, vm) if not m]
                if len(set(y[~vm])) < 2:
                    continue
                Xtr = self._matrix(tr, fit=True)
                clf = _make(fam, C).fit(_dense(fam, Xtr), y[~vm])
                z[vm] = clf.decision_function(_dense(fam, self._matrix([x for x, m in zip(train, vm) if m], fit=False)))
            ok = ~np.isnan(z)
            p = np.clip(_sigmoid(z[ok]), 1e-6, 1 - 1e-6)
            ll = -np.mean(y[ok] * np.log(p) + (1 - y[ok]) * np.log(1 - p))
            self.selection[f"{fam}:{C}"] = float(ll)
            # prefer the simpler family on (near-)ties: candidates are ordered, require a 1% gain
            if best is None or ll < best[0] * 0.99:
                best = (ll, C, z, fam)
        _, self.C, z_oof, self.family = best
        self.z_oof = z_oof  # inner out-of-fold decision values (training order), used by fusion studies
        ok = ~np.isnan(z_oof)
        zo, yo = z_oof[ok], y[ok]
        # ---- all calibrators are fitted on the inner out-of-fold decision values only
        self.calibrators = fit_calibrators(zo, yo)
        if not self.calibrate:
            self.calib = "none"
        self.platt = self.calibrators.get("platt", (1.0, 0.0)) if self.calib == "platt" else self.platt
        self.taus = {}
        for cname in self.calibrators:
            po = apply_calibrator(self.calibrators, cname, zo)
            for rule in ("point", "bound"):
                self.taus[(cname, rule)] = select_threshold(po, yo, self.target_risk, rule=rule)
        self.tau = self.taus[(self.calib, self.tau_rule)] if self.abstain else 0.5
        self.z_oof_stats = {"n": int(ok.sum()), "pos_rate": float(yo.mean())}
        self.oof_logloss = float(best[0])
        Xall = self._matrix(train, fit=True)
        self.clf = _make(self.family, self.C).fit(_dense(self.family, Xall), y)
        self.x_mean = np.asarray(Xall.mean(axis=0)).ravel()
        self.fit_seconds = time.time() - t0
        return self

    def _proba_from_z(self, z, calib: Optional[str] = None):
        if not getattr(self, "calibrators", None):  # models saved before the calibration study
            a, b = self.platt
            return _sigmoid(a * z + b)
        return apply_calibrator(self.calibrators, calib or self.calib, z)

    def predict_proba_all(self, insts: list[dict]) -> dict:
        """Probabilities under every fitted calibrator (same base model)."""
        X = self._matrix(insts, fit=False)
        z = self.clf.decision_function(_dense(self.family, X))
        return {c: apply_calibrator(self.calibrators, c, z) for c in self.calibrators}

    def predict_proba(self, insts: list[dict]) -> np.ndarray:
        X = self._matrix(insts, fit=False)
        return self._proba_from_z(self.clf.decision_function(_dense(self.family, X)))

    def explain(self, inst: dict, top: int = 8) -> list[tuple[str, float]]:
        """Occlusion attribution on the logit: z(x) - z(x with feature j set to its training
        mean). Exact coefficient*deviation for logistic models, model-agnostic for trees."""
        X = self._matrix([inst], fit=False).toarray()[0]
        names = list(self.names) + (list(self.tfidf.get_feature_names_out()) if (self.tfidf is not None and self.family == "lr_text") else [])
        z0 = float(self.clf.decision_function(X.reshape(1, -1))[0])
        idx = np.nonzero(X != self.x_mean)[0]
        Xs = np.repeat(X.reshape(1, -1), len(idx), axis=0)
        Xs[np.arange(len(idx)), idx] = self.x_mean[idx]
        zs = self.clf.decision_function(Xs) if len(idx) else np.array([])
        contrib = z0 - zs
        order = np.argsort(-np.abs(contrib))[:top]
        return [(names[idx[i]], float(contrib[i])) for i in order if abs(contrib[i]) > 1e-9]

    def save(self, path):
        with open(path, "wb") as f:
            pickle.dump(self, f)

    @staticmethod
    def load(path) -> "ProbModel":
        with open(path, "rb") as f:
            return pickle.load(f)


def _make(family: str, C):
    if family == "hgb":
        from sklearn.ensemble import HistGradientBoostingClassifier
        return HistGradientBoostingClassifier(max_depth=3, max_iter=150, learning_rate=0.05,
                                              class_weight="balanced", random_state=0)
    return LogisticRegression(C=C, class_weight="balanced", max_iter=5000)


def _dense(family: str, X):
    return X.toarray() if family == "hgb" else X


def _cp_upper(k: int, n: int, alpha: float = 0.05) -> float:
    """One-sided Clopper-Pearson upper bound of a binomial proportion."""
    from scipy.stats import beta
    return 1.0 if k >= n else float(beta.ppf(1 - alpha, k + 1, n - k))


def select_threshold(p: np.ndarray, y: np.ndarray, target_risk: float, rule: str = "point") -> float:
    """Smallest confidence threshold tau in [0.5,1] whose validation selective risk (rule='point') or
    its one-sided 95% Clopper-Pearson upper bound (rule='bound', as in selection-with-guaranteed-risk)
    is <= target_risk. Falls back to the tau with minimal risk when the target cannot be met."""
    conf = np.maximum(p, 1 - p)
    pred = (p >= 0.5).astype(int)
    best_tau, best_risk = 1.0, 1.0
    for tau in np.unique(np.concatenate([[0.5], conf])):
        m = conf >= tau
        if m.sum() < max(5, 0.05 * len(y)):
            continue
        k = int(np.sum(pred[m] != y[m]))
        risk = k / int(m.sum())
        crit = risk if rule == "point" else _cp_upper(k, int(m.sum()))
        if crit <= target_risk:
            return float(tau)
        if crit < best_risk:
            best_risk, best_tau = crit, float(tau)
    return best_tau


def fit_calibrators(z: np.ndarray, y: np.ndarray) -> dict:
    """none: sigmoid(z); platt: sigmoid(a z + b); temperature: sigmoid(z / T);
    isotonic: monotone step function of sigmoid(z) (only with >= 50 points and both classes)."""
    from scipy.optimize import minimize_scalar
    out = {"none": None}
    if len(set(y)) == 2:
        pl = LogisticRegression(C=1e6, max_iter=5000).fit(z.reshape(-1, 1), y)
        a, b = float(pl.coef_[0, 0]), float(pl.intercept_[0])
        if a > 0:
            out["platt"] = (a, b)

        def nll(logT):
            p = np.clip(_sigmoid(z / np.exp(logT)), 1e-9, 1 - 1e-9)
            return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))
        r = minimize_scalar(nll, bounds=(-3, 3), method="bounded")
        out["temperature"] = float(np.exp(r.x))
        if len(y) >= 50:
            from sklearn.isotonic import IsotonicRegression
            iso = IsotonicRegression(out_of_bounds="clip", y_min=0.0, y_max=1.0).fit(_sigmoid(z), y)
            out["isotonic"] = iso
    out.setdefault("platt", (1.0, 0.0))
    return out


def apply_calibrator(cals: dict, name: str, z: np.ndarray) -> np.ndarray:
    z = np.asarray(z, dtype=float)
    if name == "none" or name not in cals:
        return _sigmoid(z)
    c = cals[name]
    if name == "platt":
        return _sigmoid(c[0] * z + c[1])
    if name == "temperature":
        return _sigmoid(z / c)
    return np.clip(c.predict(_sigmoid(z)), 0.0, 1.0)


# ------------------------------------------------------------------ baselines
def b1_passfail(insts):
    """Operational filter: keep tests that pass on the current implementation."""
    return np.array([1.0 if i["exec_buggy"] == "P" else 0.0 for i in insts])


def coverage_ratio(i) -> float:
    from .features import graph_features
    return graph_features(Evidence(i))["c_node_cov"]


def fit_b2_coverage(train, y):
    cov = np.array([coverage_ratio(i) for i in train])
    pas = b1_passfail(train)
    best = (-1, 0.0)
    for t in np.unique(np.round(cov, 3)):
        pred = ((pas == 1) & (cov >= t)).astype(int)
        f = macro_f1_bin(y, pred)
        if f > best[0]:
            best = (f, float(t))
    return best[1]


def b2_coverage(insts, tau):
    return np.array([1.0 if (i["exec_buggy"] == "P" and coverage_ratio(i) >= tau) else 0.0 for i in insts])


def fit_b3_mutation(train, y):
    ms = np.array([np.nan if i.get("mutation_score") is None else i["mutation_score"] for i in train], dtype=float)
    pas = b1_passfail(train)
    best = (-1, 0.0)
    for t in np.unique(np.round(np.nan_to_num(ms, nan=0.0), 3)):
        pred = ((pas == 1) & (np.nan_to_num(ms, nan=0.0) >= t)).astype(int)
        f = macro_f1_bin(y, pred)
        if f > best[0]:
            best = (f, float(t))
    return best[1]


def b3_mutation(insts, tau):
    return np.array([1.0 if (i["exec_buggy"] == "P" and (i.get("mutation_score") or 0.0) >= tau) else 0.0
                     for i in insts])


def b4_rules(insts) -> np.ndarray:
    """Deterministic requirement/assertion rules. Returns 1 (VALID), 0 (INVALID), nan (UNKNOWN)."""
    from .features import requirement_alignment
    out = []
    for i in insts:
        s = requirement_alignment(Evidence(i))["doc_status"]
        out.append(1.0 if s == 1 else 0.0 if s == -1 else np.nan)
    return np.array(out)


def macro_f1_bin(y, pred) -> float:
    from sklearn.metrics import f1_score
    return float(f1_score(y, pred, average="macro", zero_division=0))
