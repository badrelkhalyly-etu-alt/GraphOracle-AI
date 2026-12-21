#!/usr/bin/env python3
"""Campaign session 1 — EXP-S1-01 (adaptive evidence fusion) and EXP-S1-02 (decision rules).

Same frozen protocol and partitions as experiments/run_experiments.py (seed 20261221, 3 x 5 grouped CV by
bug component). Nothing from an outer test fold is used for fitting, fusion weights, calibration or thresholds:
all of them are fitted on the inner grouped out-of-fold (OOF) decision values of the training part.

Channels (one ProbModel each, decision value z_c = logit-scale score):
    semantic  H_s : B5_text      (requirement + assertion text and scalars)
    graph     H_g : C_graphAll   (global CFG + coverage + assertion slice + dependences, no text)
    execution H_e : X_execOnly   (outcome on the buggy version)
Reference models (concatenation): B7_full (original GraphOracle-AI), G5_globalSlice (all evidence).

Fusion of the channel decision values (the projection to a common dimension is the scalar decision value):
    F_eq     fixed equal weights 1/3                     p = sigmoid(a * sum_c w_c z_c + b)
    F_simplex learned global weights w = softmax(v)      (alpha + beta + gamma = 1, all >= 0)
    F_gate   sample-dependent gate w(x) = softmax(W ctx(x) + v), ctx = [|z_s|, |z_g|, |z_e|, missing masks]
    F_stack  unconstrained logistic stacking on [z_s, z_g, z_e]  (reference, not convex)

Decision rules, applied to calibrated probabilities p = P(VALID | H):
    fixed      confidence max(p, 1-p) >= tau, tau from the inner OOF (point rule, target risk 0.10)
    classwise  accept if p >= tau_V, reject if 1-p >= tau_I, each chosen on inner OOF for risk <= 0.10
    bayes_Sk   d* = argmin_d sum_v L(d, v) P(v | H) for hypothetical cost scenarios (no tuning)
    crc        smallest tau with (n * Rhat(tau) + 1) / (n + 1) <= 0.05, Rhat = P(decided and wrong) on inner OOF
               (conformal-risk-control form; NO guarantee is claimed: oracles are grouped, not exchangeable)
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "java-analyzer"), str(ROOT / "decision-engine"), str(ROOT / "experiments")]
from run_experiments import load, dedupe, components, split_groups  # noqa: E402
from goengine import models as M  # noqa: E402

CHANNELS = {"s": "B5_text", "g": "C_graphAll", "e": "X_execOnly"}
REFS = ["B7_full", "G5_globalSlice"]
SCENARIOS = {  # hypothetical relative costs (c_FA, c_FR, c_HR); NOT industrial measurements
    "S1": (10.0, 3.0, 1.0),
    "S2": (5.0, 5.0, 1.0),
    "S3": (20.0, 2.0, 1.0),
}
TARGET = 0.10
CRC_ALPHA = 0.05

ap = argparse.ArgumentParser()
ap.add_argument("--repeats", type=int, default=3)
ap.add_argument("--folds", type=int, default=5)
ap.add_argument("--seed", type=int, default=20261221)
ap.add_argument("--out", default=str(ROOT / "campaign/results/EXP-S1"))
args = ap.parse_args()
out = Path(args.out)
out.mkdir(parents=True, exist_ok=True)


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


insts, _ = load([ROOT / "datasets/processed/lang"])
insts, _ = dedupe(insts)
comp = components(insts)
for i in insts:
    i["component"] = comp[i["bug"]]
y = np.array([1 if i["label"] == "VALID" else 0 for i in insts])
groups = np.array([i["component"] for i in insts])
llm, _ = load([ROOT / "datasets/processed/llm_lang"])
for i in llm:
    i["component"] = comp.get(i["bug"], "LLM-only:" + i["bug"])
g_llm = np.array([i["component"] for i in llm])

RULES = ["fixed", "classwise", "crc"] + [f"bayes_{s}" for s in SCENARIOS]
rows, rows_llm, weights_log, timing, fold_log = [], [], [], [], []
t_start = time.time()
for r in range(args.repeats):
    rng = np.random.default_rng(args.seed + r)
    masks = split_groups(groups, args.folds, rng)
    for k, te in enumerate(masks):
        tr = ~te
        train = [x for x, m in zip(insts, tr) if m]
        test = [x for x, m in zip(insts, te) if m]
        ytr = y[tr]
        lm = np.isin(g_llm, list(set(groups[te])))
        ltest = [x for x, m in zip(llm, lm) if m]
        seed = args.seed + 101 * r + k
        models = {}
        for key, view in list(CHANNELS.items()) + [(v, v) for v in REFS]:
            models[key] = M.ProbModel(view=view).fit(train, ytr, groups[tr], seed=seed)
        # inner OOF decision values of the three channels (same inner partition: same seed and groups)
        Zin = np.column_stack([models[c].z_oof for c in "sge"])
        ok = ~np.isnan(Zin).any(1)
        Cin = ctx_features(Zin, train)

        def zmat(data):
            return np.column_stack([models[c].clf.decision_function(M._dense(models[c].family,
                                    models[c]._matrix(data, fit=False))) for c in "sge"])

        Zte = zmat(test)
        Zl = zmat(ltest) if ltest else None
        cand_in, cand_te, cand_l = {}, {}, {}
        SUBSETS = {"": [0, 1, 2], "_noGraph": [0, 2], "_noSem": [1, 2], "_noExec": [0, 1]}
        for kind, sub in [(k_, "") for k_ in ["eq", "simplex", "gate", "stack"]] + \
                [("simplex", s_) for s_ in ["_noGraph", "_noSem", "_noExec"]]:
            cols_ = SUBSETS[sub]
            f = Fusion(kind).fit(Zin[ok][:, cols_], Cin[ok], ytr[ok])
            name = f"F_{kind}{sub}"
            cand_in[name] = (f.predict(Zin[ok][:, cols_], Cin[ok]), ytr[ok])
            t0 = time.perf_counter()
            cand_te[name] = f.predict(Zte[:, cols_], ctx_features(Zte, test))
            timing.append({"repeat": r, "fold": k, "method": name, "sec_per_oracle_fusion_only":
                           (time.perf_counter() - t0) / max(1, len(test))})
            if ltest:
                cand_l[name] = f.predict(Zl[:, cols_], ctx_features(Zl, ltest))
            w = f.weights(Zte[:, cols_], ctx_features(Zte, test)) if sub == "" else None
            if w is not None:
                for i, ww in zip(test, w):
                    weights_log.append((r, k, kind, i["instance_id"], i["exec_buggy"], int(i["label"] == "VALID"),
                                        *ww))
        for key in ["s", "g", "e"] + REFS:
            mdl = models[key]
            name = {"s": "C_semantic", "g": "C_graph", "e": "C_execution"}.get(key, key)
            zo = mdl.z_oof
            okm = ~np.isnan(zo)
            cand_in[name] = (M.apply_calibrator(mdl.calibrators, "platt", zo[okm]), ytr[okm])
            t0 = time.perf_counter()
            cand_te[name] = mdl.predict_proba_all(test)["platt"]
            timing.append({"repeat": r, "fold": k, "method": name,
                           "sec_per_oracle": (time.perf_counter() - t0) / max(1, len(test)),
                           "fit_seconds": mdl.fit_seconds})
            if ltest:
                cand_l[name] = mdl.predict_proba_all(ltest)["platt"]
        for name, p in cand_te.items():
            pin, yin = cand_in[name]
            params = {"fixed": M.select_threshold(pin, yin, TARGET, rule="point"),
                      "classwise": classwise_thresholds(pin, yin),
                      "crc": crc_threshold(pin, yin)}
            fold_log.append({"repeat": r, "fold": k, "method": name, "inner_nll": nll(pin, yin),
                             "tau_fixed": params["fixed"], "tau_V": params["classwise"][0],
                             "tau_I": params["classwise"][1], "tau_crc": params["crc"]})
            for rule in RULES:
                yh = decide(rule, p, params.get(rule))
                for i, pp, h in zip(test, p, yh):
                    rows.append((r, k, name, rule, i["instance_id"], i["bug"], i["component"],
                                 int(i["label"] == "VALID"), i["exec_buggy"], i["variant"], h, pp))
                if ltest:
                    pl = cand_l[name]
                    yl = decide(rule, pl, params.get(rule))
                    for i, pp, h in zip(ltest, pl, yl):
                        rows_llm.append((r, k, name, rule, i["instance_id"], i["bug"], i["component"],
                                         int(i["label"] == "VALID"), i["exec_buggy"], "llm", h, pp))
        print(f"repeat {r} fold {k} done ({time.time() - t_start:.0f}s)", flush=True)

cols = ["repeat", "fold", "method", "rule", "instance_id", "bug", "component", "y", "exec_buggy", "variant",
        "yhat", "p_valid"]
pd.DataFrame(rows, columns=cols).to_csv(out / "predictions_go_d4j.csv.gz", index=False)
pd.DataFrame(rows_llm, columns=cols).to_csv(out / "predictions_llm.csv.gz", index=False)
pd.DataFrame(weights_log, columns=["repeat", "fold", "kind", "instance_id", "exec_buggy", "y", "w_sem", "w_graph",
                                   "w_exec"]).to_csv(out / "fusion_weights.csv.gz", index=False)
pd.DataFrame(timing).to_csv(out / "timing.csv", index=False)
pd.DataFrame(fold_log).to_csv(out / "fold_log.csv", index=False)
json.dump({"id": "EXP-S1-01/02", "seed": args.seed, "repeats": args.repeats, "folds": args.folds,
           "channels": CHANNELS, "refs": REFS, "scenarios": SCENARIOS, "target_risk": TARGET,
           "crc_alpha": CRC_ALPHA, "elapsed_s": time.time() - t_start},
          open(out / "config.json", "w"), indent=1)
print("done", time.time() - t_start)
