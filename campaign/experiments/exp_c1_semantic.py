#!/usr/bin/env python3
"""EXP-C1-02 — Development cycle 1: requirement–assertion consistency (RAC, NLI) channel. DEVELOPMENT DATA ONLY.

Hypothesis (from EXP-C1-01): review is dominated by oracles whose validity depends on the intended value
(red oracles: valid vs invalid AUC 0.64; green 'obs' oracles: AUC 0.61). A pretrained entailment/contradiction signal
between the Javadoc and the verbalised assertion should separate them better than TF-IDF text and SOEG.
Same partitions as EXP-S3-01 (3 x 5 grouped CV, seed 20261221). Each arm re-selects class-specific thresholds on its
own inner out-of-fold predictions (joint-risk target 0.10), so review rates are comparable.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / p) for p in ("java-analyzer", "decision-engine", "experiments", "campaign/experiments")]
from run_experiments import load, dedupe, components, split_groups  # noqa: E402
from goengine import models as M  # noqa: E402
from goengine.semantic_nli import RAC  # noqa: E402
from goanalyzer.semantic_graph import soeg_features, SOEG_KEYS  # noqa: E402
from fusionlib import Fusion  # noqa: E402
from exp_s3_soeg import fit_channel, dec  # noqa: E402

OUT = ROOT / "campaign/results/EXP-C1-02"; OUT.mkdir(parents=True, exist_ok=True)
SEED = 20261221


def classwise(p, y, target=0.10):
    """Largest decision coverage with joint risk (wrong automatic decisions / all) <= target."""
    best = (0.0, 1.01, 1.01)
    for tv in np.round(np.arange(0.50, 1.0, 0.01), 2):
        for ti in np.round(np.arange(0.50, 1.02, 0.02), 2):
            acc = p >= tv; rej = (1 - p) >= ti
            if (np.sum(acc & (y == 0)) + np.sum(rej & (y == 1))) / len(y) <= target:
                cov = (acc | rej).mean()
                if cov > best[0]:
                    best = (cov, tv, ti)
    return best[1], best[2]


def far_at(p, y, c=0.40):
    conf = np.maximum(p, 1 - p); k = int(round(c * len(p))); o = np.argsort(-conf, kind="stable")[:k]
    return float(np.sum((p[o] >= .5) & (y[o] == 0)) / max(1, (y == 0).sum()))


def aurc(p, y):
    conf = np.maximum(p, 1 - p); o = np.argsort(-conf, kind="stable"); err = ((p[o] >= .5) != y[o]).astype(float)
    return float(np.mean(np.cumsum(err) / np.arange(1, len(err) + 1)))


def main():
    insts, _ = load([ROOT / "datasets/processed/lang"]); insts, _ = dedupe(insts)
    comp = components(insts)
    for i in insts:
        i["component"] = comp[i["bug"]]
    y = np.array([1 if i["label"] == "VALID" else 0 for i in insts]); groups = np.array([i["component"] for i in insts])
    N = RAC(ROOT / "campaign/cache/rac_features.json").features(insts)
    S = np.array([[soeg_features(i)[k] for k in SOEG_KEYS] for i in insts], float)
    ARMS = {"SEV(text+SOEG+exec)": ["text", "soeg", "exec"], "SEV+RAC": ["text", "soeg", "rac", "exec"],
            "text+RAC+exec": ["text", "rac", "exec"], "RAC+exec": ["rac", "exec"], "text+exec": ["text", "exec"]}
    preds = []
    for r in range(3):
        for k, te in enumerate(split_groups(groups, 5, np.random.default_rng(SEED + r))):
            tr = ~te; seed = SEED + 101 * r + k
            train = [x for x, m in zip(insts, tr) if m]; test = [x for x, m in zip(insts, te) if m]
            ms = M.ProbModel(view="B5_text").fit(train, y[tr], groups[tr], seed=seed)
            me = M.ProbModel(view="X_execOnly").fit(train, y[tr], groups[tr], seed=seed)
            zt = lambda mdl, d: mdl.clf.decision_function(M._dense(mdl.family, mdl._matrix(d, fit=False)))  # noqa: E731
            Zin = {"text": ms.z_oof, "exec": me.z_oof}; Zte = {"text": zt(ms, test), "exec": zt(me, test)}
            for nm, X, fam in (("soeg", S, "both"), ("rac", N, "both")):
                mdl, zo, _ = fit_channel(X[tr], y[tr], groups[tr], seed, family=fam)
                Zin[nm], Zte[nm] = zo, dec(mdl, X[te])
            for arm, ch in ARMS.items():
                Zi = np.column_stack([Zin[c] for c in ch]); ok = ~np.isnan(Zi).any(1)
                f = Fusion("simplex").fit(Zi[ok], np.zeros((ok.sum(), 1)), y[tr][ok])
                p_in = f.predict(Zi[ok], np.zeros((ok.sum(), 1)))
                tv, ti = classwise(p_in, y[tr][ok])
                p = f.predict(np.column_stack([Zte[c] for c in ch]), np.zeros((te.sum(), 1)))
                act = np.where(p >= tv, "ACCEPT", np.where(1 - p >= ti, "REJECT", "REVIEW"))
                for i, pp, a in zip(test, p, act):
                    preds.append((r, k, arm, i["instance_id"], i["component"], i["variant"], i["exec_buggy"],
                                  int(i["label"] == "VALID"), pp, a, tv, ti))
            print(f"repeat {r} fold {k}", flush=True)
    P = pd.DataFrame(preds, columns=["repeat", "fold", "arm", "instance_id", "component", "variant", "exec_buggy", "y",
                                     "p_valid", "action", "tau_V", "tau_I"])
    P.to_csv(OUT / "predictions.csv.gz", index=False)
    rows = []
    for (arm, r), g in P.groupby(["arm", "repeat"]):
        yy, pp = g.y.values, g.p_valid.values
        red = g.exec_buggy != "P"
        obs = (g.exec_buggy == "P") & (((g.variant == "obs") & (g.y == 0)) | ((g.variant == "dev") & (g.y == 1)))
        rows.append({"arm": arm, "repeat": r, "AURC": aurc(pp, yy), "FAR@0.40": far_at(pp, yy),
                     "AUC": roc_auc_score(yy, pp), "AUC_red": roc_auc_score(g.y[red], g.p_valid[red]),
                     "AUC_obs": roc_auc_score(g.y[obs], g.p_valid[obs]), "HRR": float((g.action == "REVIEW").mean()),
                     "FA": int(((g.action == "ACCEPT") & (g.y == 0)).sum()), "FR": int(((g.action == "REJECT") & (g.y == 1)).sum()),
                     "bugrev_kept": float(((g.action != "REJECT") & red & (g.y == 1)).sum() / max(1, (red & (g.y == 1)).sum()))})
    R = pd.DataFrame(rows); R.to_csv(OUT / "per_repeat.csv", index=False)
    print(R.groupby("arm").mean(numeric_only=True).drop(columns="repeat").round(3).to_string())
    # paired component bootstrap of SEV+RAC - SEV on pooled repeat-0 predictions
    rng = np.random.default_rng(SEED); out = {}
    a = P[(P.repeat == 0) & (P.arm == "SEV+RAC")].set_index("instance_id")
    b = P[(P.repeat == 0) & (P.arm == "SEV(text+SOEG+exec)")].set_index("instance_id").loc[a.index]
    comps = a.component.unique(); idx = {c: np.where(a.component.values == c)[0] for c in comps}
    for name, fn in (("FAR@0.40", far_at), ("AURC", aurc), ("HRR", None)):
        def st(df, s):
            if fn is None:
                return float((df.action.values[s] == "REVIEW").mean())
            return fn(df.p_valid.values[s], df.y.values[s])
        obs_d = st(a, np.arange(len(a))) - st(b, np.arange(len(b)))
        ds = []
        for _ in range(2000):
            s = np.concatenate([idx[c] for c in rng.choice(comps, len(comps))])
            ds.append(st(a, s) - st(b, s))
        ds = np.array(ds)
        out[name] = {"delta": obs_d, "ci": [float(np.percentile(ds, 2.5)), float(np.percentile(ds, 97.5))],
                     "p": float(min(1, 2 * min((1 + (ds <= 0).sum()) / 2001, (1 + (ds >= 0).sum()) / 2001)))}
    json.dump(out, open(OUT / "paired_SEV+RAC_vs_SEV.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
