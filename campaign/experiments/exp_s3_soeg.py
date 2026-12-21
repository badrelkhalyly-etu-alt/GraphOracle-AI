#!/usr/bin/env python3
"""EXP-S3-01 — Semantic Oracle Evidence Graph (SOEG) vs graph representations, development data only.

Representations compared (each a calibrated channel; fused with the execution channel where stated):
  A global CFG (static + dynamic global)      B assertion-level CFG (slice, static + dynamic)
  C control/data dependences                  D SOEG (assertion-sensitive semantic relations)
  E text-only semantic (B5_text, TF-IDF)       F integrated: late fusion E + D + execution (+ graph variant F+)
Reference: S2 candidate F_simplex (E + global/assertion graph + execution).
Protocol: frozen partitions (seed 20261221, 3 x 5 grouped CV by component); inner grouped OOF for C, calibration
and fusion. Also: (i) site indistinguishability of each representation, (ii) per-construction AUC of D (artefact
check), (iii) development scoring of E4 / E3 / E3b with models trained on all of GO-D4J Lang.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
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
from goanalyzer.semantic_graph import soeg_features, SOEG_KEYS  # noqa: E402
from fusionlib import Fusion  # noqa: E402

SEED = 20261221
OUT = ROOT / "campaign/results/EXP-S3-01"
OUT.mkdir(parents=True, exist_ok=True)
GV = {
    "A_globalCFG": ["g_nodes", "g_edges", "g_cyclo", "g_cyclo_graph", "g_preds", "g_loops", "g_returns", "g_throws",
                    "g_exc_edges", "g_nesting", "c_node_cov", "c_pred_cov", "c_pred_partial", "c_pred_full",
                    "c_exc_path_cov", "c_return_cov", "c_frontier", "c_has_cov"],
    "B_assertCFG": ["s_size", "s_cd_only_size", "s_preds", "s_pred_ratio", "s_exc", "s_cov", "s_pred_partial",
                    "s_pred_uncovered", "s_returns_cov", "s_cd_depth"],
    "C_deps": ["d_dd_edges", "d_cd_edges", "d_params_in_preds", "d_boundary_arg_in_pred", "d_literal_args",
               "d_args_resolved"],
}


def sig(z):
    return 1 / (1 + np.exp(-np.clip(z, -30, 30)))


def matrix(insts, cols, names, X):
    if cols == "SOEG":
        return np.array([[soeg_features(i)[k] for k in SOEG_KEYS] for i in insts], float)
    idx = [names.index(c) for c in cols]
    return X[:, idx]


def fit_channel(Xtr, ytr, gtr, seed, family="lr"):
    ug = np.array(sorted(set(gtr)))
    rng = np.random.default_rng(seed)
    rng.shuffle(ug)
    folds = [np.isin(gtr, f) for f in np.array_split(ug, 4)]
    best = None
    grid = [("lr", C) for C in (0.01, 0.1, 1.0, 10.0)] + ([("hgb", None)] if family == "both" else [])
    for fam, C in grid:
        z = np.full(len(ytr), np.nan)
        for vm in folds:
            if len(set(ytr[~vm])) < 2:
                continue
            mdl = make(fam, C).fit(Xtr[~vm], ytr[~vm])
            z[vm] = dec(mdl, Xtr[vm])
        ok = ~np.isnan(z)
        p = np.clip(sig(z[ok]), 1e-6, 1 - 1e-6)
        ll = -np.mean(ytr[ok] * np.log(p) + (1 - ytr[ok]) * np.log(1 - p))
        if best is None or ll < best[0] * 0.99:
            best = (ll, fam, C, z)
    mdl = make(best[1], best[2]).fit(Xtr, ytr)
    return mdl, best[3], best[1]


def make(fam, C):
    if fam == "hgb":
        return HistGradientBoostingClassifier(max_depth=3, max_iter=200, learning_rate=0.05, random_state=0)
    from sklearn.pipeline import make_pipeline
    return make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=3000))


def dec(mdl, X):
    if hasattr(mdl, "decision_function"):
        return mdl.decision_function(X)
    p = np.clip(mdl.predict_proba(X)[:, 1], 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def main():
    insts, _ = load([ROOT / "datasets/processed/lang"])
    insts, _ = dedupe(insts)
    comp = components(insts)
    for i in insts:
        i["component"] = comp[i["bug"]]
    y = np.array([1 if i["label"] == "VALID" else 0 for i in insts])
    groups = np.array([i["component"] for i in insts])
    names, X, _ = scalar_features(insts)
    X = np.asarray(X, float)
    S = matrix(insts, "SOEG", names, X)
    np.save(OUT / "soeg_matrix_lang.npy", S)

    # (i) indistinguishability: invalid oracles whose representation vector equals that of some valid oracle
    indist = {}
    reps = {k: matrix(insts, v, names, X) for k, v in GV.items()}
    reps["D_SOEG"] = S
    for k, R in reps.items():
        keys = [tuple(np.round(r, 6)) for r in R]
        vk = {kk for kk, yy in zip(keys, y) if yy == 1}
        indist[k] = {"invalid_with_identical_valid_vector": float(np.mean([kk in vk for kk, yy in zip(keys, y) if yy == 0])),
                     "n_distinct": len(set(keys))}
    json.dump(indist, open(OUT / "indistinguishability.json", "w"), indent=1)
    print(json.dumps(indist, indent=1))

    rows, preds = [], []
    for r in range(3):
        masks = split_groups(groups, 5, np.random.default_rng(SEED + r))
        for k, te in enumerate(masks):
            tr = ~te
            seed = SEED + 101 * r + k
            train = [x for x, m in zip(insts, tr) if m]
            test = [x for x, m in zip(insts, te) if m]
            ms = M.ProbModel(view="B5_text").fit(train, y[tr], groups[tr], seed=seed)
            me = M.ProbModel(view="X_execOnly").fit(train, y[tr], groups[tr], seed=seed)
            mg = M.ProbModel(view="C_graphAll").fit(train, y[tr], groups[tr], seed=seed)

            def zt(mdl, d):
                return mdl.clf.decision_function(M._dense(mdl.family, mdl._matrix(d, fit=False)))

            Zin = {"E_text": ms.z_oof, "exec": me.z_oof, "G_all": mg.z_oof}
            Zte = {"E_text": zt(ms, test), "exec": zt(me, test), "G_all": zt(mg, test)}
            for nm, R in reps.items():
                mdl, zo, fam = fit_channel(R[tr], y[tr], groups[tr], seed, family="both" if nm == "D_SOEG" else "lr")
                Zin[nm], Zte[nm] = zo, dec(mdl, R[te])
            yte = y[te]
            combos = {
                "A_globalCFG+exec": ["A_globalCFG", "exec"], "B_assertCFG+exec": ["B_assertCFG", "exec"],
                "C_deps+exec": ["C_deps", "exec"], "D_SOEG+exec": ["D_SOEG", "exec"], "E_text+exec": ["E_text", "exec"],
                "F_integrated(E+D+exec)": ["E_text", "D_SOEG", "exec"],
                "F+_integrated(E+D+G+exec)": ["E_text", "D_SOEG", "G_all", "exec"],
                "S2_candidate(E+G+exec)": ["E_text", "G_all", "exec"],
                "D_SOEG+E_text(no exec)": ["D_SOEG", "E_text"],
            }
            rec = {"repeat": r, "fold": k}
            for nm in ["A_globalCFG", "B_assertCFG", "C_deps", "D_SOEG", "E_text", "exec"]:
                rec[f"auc_{nm}"] = roc_auc_score(yte, Zte[nm])
            for cname, chans in combos.items():
                Zi = np.column_stack([Zin[c] for c in chans])
                ok = ~np.isnan(Zi).any(1)
                f = Fusion("simplex").fit(Zi[ok], np.zeros((ok.sum(), 1)), y[tr][ok])
                p = f.predict(np.column_stack([Zte[c] for c in chans]), np.zeros((te.sum(), 1)))
                rec[f"aurc_{cname}"] = MT.aurc(yte, p)
                for i, pp in zip(test, p):
                    preds.append((r, k, cname, i["instance_id"], i["component"], i["variant"], i["exec_buggy"],
                                  int(i["label"] == "VALID"), pp))
            rows.append(rec)
            print(f"repeat {r} fold {k}", flush=True)
    R = pd.DataFrame(rows)
    R.to_csv(OUT / "per_fold.csv", index=False)
    P = pd.DataFrame(preds, columns=["repeat", "fold", "method", "instance_id", "component", "variant", "exec_buggy",
                                     "y", "p_valid"])
    P.to_csv(OUT / "predictions.csv.gz", index=False)
    print(R.drop(columns=["repeat", "fold"]).agg(["mean", "std"]).T.round(3).to_string())


if __name__ == "__main__":
    main()
