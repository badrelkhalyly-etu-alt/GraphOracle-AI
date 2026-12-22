"""Fusion and decision-rule library shared by campaign experiments (extracted verbatim from EXP-S1)."""
import numpy as np
from scipy.optimize import minimize

SCENARIOS = {"S1": (10.0, 3.0, 1.0), "S2": (5.0, 5.0, 1.0), "S3": (20.0, 2.0, 1.0)}  # hypothetical
TARGET = 0.10
CRC_ALPHA = 0.05


def sig(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))


def nll(p, y):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))


def softmax(a):
    a = a - a.max(axis=-1, keepdims=True)
    e = np.exp(a)
    return e / e.sum(axis=-1, keepdims=True)


def ctx_features(Z, insts):
    miss_cov = np.array([0.0 if i.get("coverage") else 1.0 for i in insts])
    miss_exec = np.array([1.0 if i.get("exec_buggy") in (None, "NA") else 0.0 for i in insts])
    return np.column_stack([np.abs(Z), miss_cov, miss_exec])


class Fusion:
    """Convex fusion of channel decision values, fitted by L2-regularised log-loss on inner OOF values."""

    def __init__(self, kind, l2=1e-2):
        self.kind, self.l2 = kind, l2

    def _w(self, th, C):
        m = self.m
        if self.kind == "eq":
            return np.full((len(C), m), 1 / m)
        if self.kind == "simplex":
            return np.tile(softmax(th[2:2 + m]), (len(C), 1))
        if self.kind == "gate":
            W = th[2 + m:2 + m + m * C.shape[1]].reshape(m, C.shape[1])
            return softmax(C @ W.T + th[2:2 + m])
        raise ValueError(self.kind)

    def _p(self, th, Z, C):
        if self.kind == "stack":
            return sig(Z @ th[2:2 + self.m] + th[1])
        w = self._w(th, C)
        return sig(th[0] * (w * Z).sum(1) + th[1])

    def fit(self, Z, C, y):
        self.mu, self.sd = Z.mean(0), Z.std(0) + 1e-9
        self.cmu, self.csd = C.mean(0), C.std(0) + 1e-9
        Zs, Cs = (Z - self.mu) / self.sd, (C - self.cmu) / self.csd
        self.m = m = Z.shape[1]
        n = 2 + m + (m * C.shape[1] if self.kind == "gate" else 0)
        th0 = np.zeros(n)
        th0[0] = 1.0
        if self.kind == "stack":
            th0[2:2 + m] = 0.3

        def obj(th):
            reg = self.l2 * np.sum(th[2:] ** 2)
            return nll(self._p(th, Zs, Cs), y) + reg

        self.th = minimize(obj, th0, method="L-BFGS-B").x
        return self

    def predict(self, Z, C):
        return self._p(self.th, (Z - self.mu) / self.sd, (C - self.cmu) / self.csd)

    def weights(self, Z, C):
        if self.kind == "stack":
            return None
        return self._w(self.th, (C - self.cmu) / self.csd)


def classwise_thresholds(p, y):
    """Smallest tau_V such that accepted risk <= TARGET, same for rejection (inner OOF only)."""
    def pick(score, wrong):
        best = 1.0
        for t in np.unique(np.round(score, 4))[::-1]:
            m = score >= t
            if m.sum() >= 10 and wrong[m].mean() <= TARGET:
                best = t
        return float(best)
    return pick(p, y == 0), pick(1 - p, y == 1)


def crc_threshold(p, y):
    conf = np.maximum(p, 1 - p)
    wrong = (p >= 0.5).astype(int) != y
    n = len(y)
    for t in np.sort(np.unique(np.round(conf, 4))):
        r = np.mean((conf >= t) & wrong)
        if (n * r + 1) / (n + 1) <= CRC_ALPHA:
            return float(t)
    return 1.01


def decide(rule, p, params):
    """Returns verdict array: 1 VALID, 0 INVALID, nan abstain."""
    if rule == "fixed" or rule == "crc":
        conf = np.maximum(p, 1 - p)
        return np.where(conf >= params, (p >= 0.5).astype(float), np.nan)
    if rule == "classwise":
        tv, ti = params
        out = np.full(len(p), np.nan)
        out[p >= tv] = 1.0
        out[(1 - p) >= ti] = 0.0
        out[(p >= tv) & ((1 - p) >= ti)] = np.nan
        return out
    if rule.startswith("bayes_"):
        cfa, cfr, chr_ = SCENARIOS[rule[6:]]
        r_acc, r_rej, r_rev = cfa * (1 - p), cfr * p, np.full(len(p), chr_)
        R = np.column_stack([r_acc, r_rej, r_rev])
        a = R.argmin(1)
        return np.where(a == 0, 1.0, np.where(a == 1, 0.0, np.nan))
    raise ValueError(rule)




# ---------------------------------------------------------------- frozen S2 candidate (late fusion)
import sys as _sys  # noqa: E402
from pathlib import Path as _P  # noqa: E402
_R = _P(__file__).resolve().parents[2]
_sys.path[:0] = [str(_R / "java-analyzer"), str(_R / "decision-engine")]
from goengine import models as M  # noqa: E402
CHANNELS = {"s": "B5_text", "g": "C_graphAll", "e": "X_execOnly"}


class LateFusionModel:
    """Three channel models + convex fusion of their decision values (alpha + beta + gamma = 1)."""

    def __init__(self, channels=("s", "g", "e")):
        self.channels = list(channels)

    def fit(self, insts, y, groups, seed):
        self.models = {c: M.ProbModel(view=CHANNELS[c]).fit(insts, y, groups, seed=seed) for c in self.channels}
        Zin = np.column_stack([self.models[c].z_oof for c in self.channels])
        ok = ~np.isnan(Zin).any(1)
        self.fusion = Fusion("simplex").fit(Zin[ok], np.zeros((ok.sum(), 1)), y[ok])
        p_in = self.fusion.predict(Zin[ok], np.zeros((ok.sum(), 1)))
        self.tau_fixed = M.select_threshold(p_in, y[ok], 0.10, rule="point")
        self.tau_crc = crc_threshold(p_in, y[ok])
        conf = np.maximum(p_in, 1 - p_in)
        self.tau_cov40_dev = float(np.quantile(conf, 0.60))  # development operating point for coverage 0.40
        self.weights = self.fusion.weights(Zin[:1], np.zeros((1, 1)))[0].tolist()
        self.inner_n = int(ok.sum())
        return self

    def decision_values(self, insts):
        return np.column_stack([self.models[c].clf.decision_function(
            M._dense(self.models[c].family, self.models[c]._matrix(insts, fit=False))) for c in self.channels])

    def predict_proba(self, insts):
        Z = self.decision_values(insts)
        return self.fusion.predict(Z, np.zeros((len(Z), 1)))




# ---------------------------------------------------------------- frozen S3 candidate (semantic + SOEG + execution)
class SOEGFusionModel:
    """Late fusion of text semantics (B5_text), the Semantic Oracle Evidence Graph channel and execution evidence.
    Thresholds: class-specific (tau_V, tau_I) from inner OOF values (EXP-S3-02 selection)."""

    def fit(self, insts, y, groups, seed):
        from goanalyzer.semantic_graph import soeg_features, SOEG_KEYS
        from exp_s3_soeg import fit_channel
        self.keys = list(SOEG_KEYS)
        self.ms = M.ProbModel(view="B5_text").fit(insts, y, groups, seed=seed)
        self.me = M.ProbModel(view="X_execOnly").fit(insts, y, groups, seed=seed)
        S = np.array([[soeg_features(i)[k] for k in self.keys] for i in insts], float)
        self.md, zd, self.soeg_family = fit_channel(S, y, groups, seed, family="both")
        Zin = np.column_stack([self.ms.z_oof, zd, self.me.z_oof])
        ok = ~np.isnan(Zin).any(1)
        self.fusion = Fusion("simplex").fit(Zin[ok], np.zeros((ok.sum(), 1)), y[ok])
        p_in = self.fusion.predict(Zin[ok], np.zeros((ok.sum(), 1)))
        self.tau_V, self.tau_I = classwise_thresholds(p_in, y[ok])
        self.tau_fixed = M.select_threshold(p_in, y[ok], 0.10, rule="point")
        self.weights = self.fusion.weights(Zin[:1], np.zeros((1, 1)))[0].tolist()
        return self

    def decision_values(self, insts):
        from goanalyzer.semantic_graph import soeg_features
        from exp_s3_soeg import dec
        S = np.array([[soeg_features(i)[k] for k in self.keys] for i in insts], float)
        zs = self.ms.clf.decision_function(M._dense(self.ms.family, self.ms._matrix(insts, fit=False)))
        ze = self.me.clf.decision_function(M._dense(self.me.family, self.me._matrix(insts, fit=False)))
        return np.column_stack([zs, dec(self.md, S), ze])

    def predict_proba(self, insts):
        Z = self.decision_values(insts)
        return self.fusion.predict(Z, np.zeros((len(Z), 1)))


class RACSEVFusionModel:
    """Semantic-evidence verifier augmented with the requirement–assertion consistency (RAC) channel:
    late fusion of text (B5_text), SOEG, RAC (pretrained NLI entailment/contradiction features) and execution.
    Thresholds: class-specific (tau_V, tau_I) from inner OOF values, same rule as SOEGFusionModel.
    Optional cost-aware decision: Bayes action argmin{(1-p) c_FA, p c_FR, c_HR} when costs are supplied."""

    def fit(self, insts, y, groups, seed, rac_cache):
        from goanalyzer.semantic_graph import soeg_features, SOEG_KEYS
        from goengine.semantic_nli import RAC
        from exp_s3_soeg import fit_channel
        self.keys = list(SOEG_KEYS)
        self.rac_cache = str(rac_cache)
        self.ms = M.ProbModel(view="B5_text").fit(insts, y, groups, seed=seed)
        self.me = M.ProbModel(view="X_execOnly").fit(insts, y, groups, seed=seed)
        S = np.array([[soeg_features(i)[k] for k in self.keys] for i in insts], float)
        N = RAC(rac_cache).features(insts)
        self.md, zd, self.soeg_family = fit_channel(S, y, groups, seed, family="both")
        self.mr, zr, self.rac_family = fit_channel(N, y, groups, seed, family="both")
        Zin = np.column_stack([self.ms.z_oof, zd, zr, self.me.z_oof])
        ok = ~np.isnan(Zin).any(1)
        self.fusion = Fusion("simplex").fit(Zin[ok], np.zeros((ok.sum(), 1)), y[ok])
        p_in = self.fusion.predict(Zin[ok], np.zeros((ok.sum(), 1)))
        self.tau_V, self.tau_I = classwise_thresholds(p_in, y[ok])
        self.weights = self.fusion.weights(Zin[:1], np.zeros((1, 1)))[0].tolist()
        return self

    def decision_values(self, insts, rac_cache=None):
        from goanalyzer.semantic_graph import soeg_features
        from goengine.semantic_nli import RAC
        from exp_s3_soeg import dec
        S = np.array([[soeg_features(i)[k] for k in self.keys] for i in insts], float)
        N = RAC(rac_cache or self.rac_cache).features(insts)
        zs = self.ms.clf.decision_function(M._dense(self.ms.family, self.ms._matrix(insts, fit=False)))
        ze = self.me.clf.decision_function(M._dense(self.me.family, self.me._matrix(insts, fit=False)))
        return np.column_stack([zs, dec(self.md, S), dec(self.mr, N), ze])

    def predict_proba(self, insts, rac_cache=None):
        Z = self.decision_values(insts, rac_cache)
        return self.fusion.predict(Z, np.zeros((len(Z), 1)))

    @staticmethod
    def bayes_decision(p, c_fa, c_fr, c_hr=1.0):
        ea, er = (1 - p) * c_fa, p * c_fr
        return np.where((ea <= er) & (ea <= c_hr), 1.0, np.where((er < ea) & (er <= c_hr), 0.0, np.nan))
