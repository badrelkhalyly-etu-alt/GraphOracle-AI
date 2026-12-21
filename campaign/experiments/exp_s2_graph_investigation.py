#!/usr/bin/env python3
"""EXP-S2-01 — Why does graph-free late fusion match the full model? Static vs dynamic vs assertion-specific graph evidence.

Same frozen partitions (seed 20261221, 3 x 5 grouped CV). Graph variants (scalar logistic models, C chosen on inner
grouped folds, Platt-style calibration through the fusion layer):
    GS  static global CFG          graph_struct
    GD  dynamic global (test-method coverage of the CFG)      graph_cov
    AS  assertion-specific static  slice size/predicates/exceptions + dependence edges
    AD  assertion-specific dynamic executed slice nodes/predicates/returns (coverage is per test method)
    GA  all graph evidence
Measurements: (a) standalone AUC on test folds; (b) increment over semantic+execution fusion (test AURC, log-loss);
(c) redundancy with execution (correlation, within-outcome AUC); (d) structural indistinguishability: how often an
invalid oracle has a valid sibling with an identical graph vector (same assertion site, different expected value).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "java-analyzer"), str(ROOT / "decision-engine"), str(ROOT / "experiments"),
                str(ROOT / "campaign/experiments")]
from run_experiments import load, dedupe, components, split_groups  # noqa: E402
from goengine import models as M  # noqa: E402
from goengine import metrics as MT  # noqa: E402
from goengine.features import scalar_features  # noqa: E402

SEED = 20261221
OUT = ROOT / "campaign/results/EXP-S2-01"
OUT.mkdir(parents=True, exist_ok=True)
VAR = {
    "GS": ["g_nodes", "g_edges", "g_cyclo", "g_cyclo_graph", "g_preds", "g_loops", "g_returns", "g_throws",
           "g_exc_edges", "g_nesting"],
    "GD": ["c_node_cov", "c_pred_cov", "c_pred_partial", "c_pred_full", "c_exc_path_cov", "c_return_cov",
           "c_frontier", "c_has_cov"],
    "AS": ["s_size", "s_cd_only_size", "s_preds", "s_pred_ratio", "s_exc", "d_dd_edges", "d_cd_edges",
           "d_params_in_preds", "d_boundary_arg_in_pred", "d_literal_args", "d_args_resolved"],
    "AD": ["s_cov", "s_pred_partial", "s_pred_uncovered", "s_returns_cov", "s_cd_depth"],
}
VAR["GA"] = VAR["GS"] + VAR["GD"] + VAR["AS"] + VAR["AD"]


def sig(z):
    return 1 / (1 + np.exp(-np.clip(z, -30, 30)))


insts, _ = load([ROOT / "datasets/processed/lang"])
insts, _ = dedupe(insts)
comp = components(insts)
for i in insts:
    i["component"] = comp[i["bug"]]
y = np.array([1 if i["label"] == "VALID" else 0 for i in insts])
groups = np.array([i["component"] for i in insts])
names, X, _ = scalar_features(insts)
X = np.asarray(X, float)
col = {n: k for k, n in enumerate(names)}

# (d) structural indistinguishability
site = [(i["bug"], i.get("test_method", i["instance_id"].split("@")[0]), i.get("assert_index", None),
         i["focal"]["signature"]) for i in insts]
dfi = pd.DataFrame({"site": [str(s) for s in site], "y": y,
                    "gkey": [tuple(np.round(X[k, [col[n] for n in VAR["GA"]]], 6)) for k in range(len(insts))],
                    "variant": [i["variant"] for i in insts]})
inv = dfi[dfi.y == 0]
valid_keys = set(dfi[dfi.y == 1].gkey)
same_vec = inv.gkey.isin(valid_keys).mean()
dup = dfi.groupby("gkey").y.agg(["min", "max", "size"])
mixed_share = (dup[(dup["min"] == 0) & (dup["max"] == 1)]["size"].sum()) / len(dfi)
print(f"invalid oracles whose full graph vector equals that of some valid oracle: {same_vec:.3f}")
print(f"share of oracles in graph-vector classes containing both labels: {mixed_share:.3f}")


def fit_lr(Xtr, ytr, gtr, seed):
    """C chosen by inner grouped log-loss; returns fitted scaler+model and inner OOF decision values."""
    ug = np.array(sorted(set(gtr)))
    rng = np.random.default_rng(seed)
    rng.shuffle(ug)
    folds = [np.isin(gtr, f) for f in np.array_split(ug, 4)]
    best = None
    for C in (0.01, 0.1, 1.0, 10.0):
        z = np.full(len(ytr), np.nan)
        for vm in folds:
            if len(set(ytr[~vm])) < 2:
                continue
            sc = StandardScaler().fit(Xtr[~vm])
            m = LogisticRegression(C=C, max_iter=2000).fit(sc.transform(Xtr[~vm]), ytr[~vm])
            z[vm] = m.decision_function(sc.transform(Xtr[vm]))
        ok = ~np.isnan(z)
        p = np.clip(sig(z[ok]), 1e-6, 1 - 1e-6)
        ll = -np.mean(ytr[ok] * np.log(p) + (1 - ytr[ok]) * np.log(1 - p))
        if best is None or ll < best[0]:
            best = (ll, C, z)
    sc = StandardScaler().fit(Xtr)
    m = LogisticRegression(C=best[1], max_iter=2000).fit(sc.transform(Xtr), ytr)
    return sc, m, best[2]


def fuse(Zin, yin, Zte):
    from fusionlib import Fusion  # noqa
    f = Fusion("simplex").fit(Zin, np.zeros((len(Zin), 1)), yin)
    return f.predict(Zte, np.zeros((len(Zte), 1)))


rows, zrows = [], []
for r in range(3):
    rng = np.random.default_rng(SEED + r)
    masks = split_groups(groups, 5, rng)
    for k, te in enumerate(masks):
        tr = ~te
        seed = SEED + 101 * r + k
        train = [x for x, m in zip(insts, tr) if m]
        test = [x for x, m in zip(insts, te) if m]
        ms = M.ProbModel(view="B5_text").fit(train, y[tr], groups[tr], seed=seed)
        me = M.ProbModel(view="X_execOnly").fit(train, y[tr], groups[tr], seed=seed)

        def zt(mdl, data):
            return mdl.clf.decision_function(M._dense(mdl.family, mdl._matrix(data, fit=False)))

        Zin = {"s": ms.z_oof, "e": me.z_oof}
        Zte = {"s": zt(ms, test), "e": zt(me, test)}
        for v, cols in VAR.items():
            ci = [col[n] for n in cols]
            sc, m, zo = fit_lr(X[tr][:, ci], y[tr], groups[tr], seed)
            Zin[v] = zo
            Zte[v] = m.decision_function(sc.transform(X[te][:, ci]))
        ok = ~np.isnan(np.column_stack(list(Zin.values()))).any(1)
        ytr = y[tr][ok]
        base_in = np.column_stack([Zin["s"][ok], Zin["e"][ok]])
        base_te = np.column_stack([Zte["s"], Zte["e"]])
        p_base = fuse(base_in, ytr, base_te)
        yte = y[te]
        rec = {"repeat": r, "fold": k}
        for v in VAR:
            rec[f"auc_{v}"] = roc_auc_score(yte, Zte[v]) if len(set(yte)) > 1 else np.nan
            p_v = fuse(np.column_stack([base_in, Zin[v][ok]]), ytr, np.column_stack([base_te, Zte[v]]))
            rec[f"aurc_SE+{v}"] = MT.aurc(yte, p_v)
            rec[f"ll_SE+{v}"] = -np.mean(yte * np.log(np.clip(p_v, 1e-6, 1)) + (1 - yte) * np.log(np.clip(1 - p_v, 1e-6, 1)))
            rec[f"corr_{v}_exec"] = np.corrcoef(Zte[v], Zte["e"])[0, 1]
        rec["aurc_SE"] = MT.aurc(yte, p_base)
        rec["ll_SE"] = -np.mean(yte * np.log(np.clip(p_base, 1e-6, 1)) + (1 - yte) * np.log(np.clip(1 - p_base, 1e-6, 1)))
        rows.append(rec)
        for idx, i in enumerate(test):
            zrows.append({"repeat": r, "instance_id": i["instance_id"], "y": int(yte[idx]), "exec": i["exec_buggy"],
                          **{f"z_{v}": Zte[v][idx] for v in Zte}})
        print(f"repeat {r} fold {k}", flush=True)

R = pd.DataFrame(rows)
R.to_csv(OUT / "per_fold.csv", index=False)
Z = pd.DataFrame(zrows)
Z.to_csv(OUT / "test_decision_values.csv.gz", index=False)
summ = R.drop(columns=["repeat", "fold"]).agg(["mean", "std"]).T
summ.to_csv(OUT / "summary.csv")
# within-outcome AUC (does graph evidence discriminate once the execution outcome is known?)
w = []
for v in list(VAR) + ["s", "e"]:
    for e, g in Z.groupby("exec"):
        if g.y.nunique() == 2:
            w.append({"variant": v, "exec": e, "n": len(g), "n_invalid": int((g.y == 0).sum()),
                      "auc": roc_auc_score(g.y, g[f"z_{v}"])})
W = pd.DataFrame(w)
W.to_csv(OUT / "within_outcome_auc.csv", index=False)
pd.DataFrame([{"invalid_with_identical_valid_graph_vector": same_vec,
               "share_in_mixed_label_graph_classes": mixed_share}]).to_csv(OUT / "indistinguishability.csv", index=False)
print(summ.round(3).to_string())
print(W.pivot(index="variant", columns="exec", values="auc").round(3).to_string())
