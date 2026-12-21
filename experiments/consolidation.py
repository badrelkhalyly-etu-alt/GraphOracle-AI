#!/usr/bin/env python3
"""Consolidation study (Priorities 1-3), same frozen protocol and splits as run_experiments.py.

P2  CFG study:   A1_noCFG (no graph) | B7_full (global CFG) | G3_slice (assertion-level slice)
                 | G4_sliceDeps (slice + control/data dependences) | G5_globalSlice (all graph evidence)
P3  calibration: none | platt | temperature | isotonic  x  threshold rule point | bound (95% CP)
P1  LLM corpus:  genuine LLM-generated oracles, scored by the fold model that did NOT see their
                 bug component (no tuning on their labels); artifact probe on GO-D4J.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "java-analyzer"), str(ROOT / "decision-engine"), str(ROOT / "experiments")]
from run_experiments import load, dedupe, components, split_groups  # noqa: E402
from goengine import models as M  # noqa: E402
from goengine import metrics as MT  # noqa: E402

VIEWS = ["A1_noCFG", "B7_full", "G3_slice", "G4_sliceDeps", "G5_globalSlice"]
ap = argparse.ArgumentParser()
ap.add_argument("--repeats", type=int, default=3)
ap.add_argument("--folds", type=int, default=5)
ap.add_argument("--seed", type=int, default=20261221)
ap.add_argument("--out", default=str(ROOT / "results/consolidation"))
args = ap.parse_args()
out = Path(args.out)
out.mkdir(parents=True, exist_ok=True)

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
y_llm = np.array([1 if i["label"] == "VALID" else 0 for i in llm])
g_llm = np.array([i["component"] for i in llm])

rows_oof, rows_llm, fold_info = [], [], []
for r in range(args.repeats):
    rng = np.random.default_rng(args.seed + r)
    masks = split_groups(groups, args.folds, rng)          # identical partitions to run_experiments.py
    for k, te in enumerate(masks):
        tr = ~te
        train = [x for x, m in zip(insts, tr) if m]
        test = [x for x, m in zip(insts, te) if m]
        test_comps = set(groups[te])
        lm = np.isin(g_llm, list(test_comps))
        ltest = [x for x, m in zip(llm, lm) if m]
        # operational baselines on the LLM corpus (thresholds from training part)
        if ltest:
            t2 = M.fit_b2_coverage(train, y[tr])
            for name, yh in (("B1_passfail", M.b1_passfail(ltest)), ("B2_coverage", M.b2_coverage(ltest, t2)),
                             ("B4_rules", M.b4_rules(ltest))):
                for i, h in zip(ltest, yh):
                    rows_llm.append((r, name, "-", "-", i["instance_id"], i["bug"], int(i["label"] == "VALID"),
                                     i["exec_buggy"], h, np.nan))
        for view in VIEWS:
            pm = M.ProbModel(view=view).fit(train, y[tr], groups[tr], seed=args.seed + 101 * r + k)
            P = pm.predict_proba_all(test)
            PL = pm.predict_proba_all(ltest) if ltest else {}
            fold_info.append({"repeat": r, "fold": k, "view": view, "family": pm.family, "C": pm.C,
                              **{f"tau_{c}_{rule}": t for (c, rule), t in pm.taus.items()}})
            for cname, p in P.items():
                for rule in ("point", "bound"):
                    tau = pm.taus[(cname, rule)]
                    conf = np.maximum(p, 1 - p)
                    yh = np.where(conf >= tau, (p >= 0.5).astype(float), np.nan)
                    for i, pp, h in zip(test, p, yh):
                        rows_oof.append((r, view, cname, rule, i["instance_id"], i["bug"], i["component"],
                                         int(i["label"] == "VALID"), i["exec_buggy"], i["variant"], h, pp))
                    if ltest:
                        pl = PL[cname]
                        cl = np.maximum(pl, 1 - pl)
                        yl = np.where(cl >= tau, (pl >= 0.5).astype(float), np.nan)
                        for i, pp, h in zip(ltest, pl, yl):
                            rows_llm.append((r, view, cname, rule, i["instance_id"], i["bug"],
                                             int(i["label"] == "VALID"), i["exec_buggy"], h, pp))
        print(f"repeat {r} fold {k} done", flush=True)

oof = pd.DataFrame(rows_oof, columns=["repeat", "view", "calib", "rule", "instance_id", "bug", "component", "y",
                                      "exec_buggy", "variant", "yhat", "p_valid"])
oof.to_csv(out / "oof_consolidation.csv.gz", index=False)
lo = pd.DataFrame(rows_llm, columns=["repeat", "method", "calib", "rule", "instance_id", "bug", "y", "exec_buggy",
                                     "yhat", "p_valid"])
lo.to_csv(out / "llm_predictions.csv.gz", index=False)
pd.DataFrame(fold_info).to_csv(out / "fold_info.csv", index=False)


def summarise(df, keys):
    res = []
    for key, g in df.groupby(keys):
        per = []
        for r, gr in g.groupby("repeat"):
            m = MT.selective_metrics(gr.y.values, gr.yhat.values)
            m.pop("confusion")
            if gr.p_valid.notna().all():
                p = gr.p_valid.values
                m.update(brier=MT.brier(gr.y.values, p), ece=MT.ece(gr.y.values, p),
                         aurc=MT.aurc(gr.y.values, p), risk_at_cov80=MT.risk_at_coverage(gr.y.values, p, 0.8),
                         full_cov_accuracy=float(np.mean((p >= 0.5) == gr.y.values)))
                # coverage reachable at <=10% risk on the test fold (post-hoc, reporting only)
                cov, risk = MT.risk_coverage(gr.y.values, p)
                okc = cov[risk <= 0.10]
                m["max_cov_at_risk10_posthoc"] = float(okc.max()) if len(okc) else 0.0
            m.update(MT.bug_detection(gr.bug.values, gr.exec_buggy.values, gr.y.values, gr.yhat.values))
            per.append(m)
        P = pd.DataFrame(per)
        row = dict(zip(keys, key if isinstance(key, tuple) else (key,)))
        for c in P.columns:
            row[c] = P[c].mean()
            row[c + "_sd"] = P[c].std()
        res.append(row)
    return pd.DataFrame(res)


tab = summarise(oof, ["view", "calib", "rule"])
tab.to_csv(out / "cfg_and_calibration_study.csv", index=False)
cols = ["view", "calib", "rule", "decision_coverage", "selective_risk", "false_acceptance_rate", "false_rejection_rate",
        "aurc", "risk_at_cov80", "brier", "ece", "full_cov_accuracy", "max_cov_at_risk10_posthoc"]
print(tab[cols].round(3).to_string())
llm_tab = summarise(lo.assign(component=lo.bug), ["method", "calib", "rule"])
llm_tab.to_csv(out / "llm_corpus_eval.csv", index=False)
print(llm_tab[["method", "calib", "rule", "n", "decision_coverage", "selective_risk", "false_rejection_rate",
               "bug_detection_rate", "full_cov_accuracy"]].round(3).to_string())

# ---- artifact probe: can the evidence features predict how an oracle was constructed?
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402
from goengine.features import scalar_features  # noqa: E402
names, X, gr_ = scalar_features(insts)
keep = [names.index(n) for g in ("requirement", "assertion", "graph", "execution") for n in gr_[g]]
X = X[:, keep]
origin = np.array([0 if i["variant"] == "dev" else 1 for i in insts])
aucs = {}
for subset, mask in (("all", np.ones(len(insts), bool)), ("passing_on_buggy", np.array([i["exec_buggy"] == "P" for i in insts])),
                     ("failing_on_buggy", np.array([i["exec_buggy"] != "P" for i in insts]))):
    pr = np.full(len(insts), np.nan)
    rng = np.random.default_rng(args.seed)
    for te in split_groups(groups, 5, rng):
        trm, tem = (~te) & mask, te & mask
        if len(set(origin[trm])) < 2 or tem.sum() == 0:
            continue
        from sklearn.preprocessing import StandardScaler
        sc = StandardScaler().fit(X[trm])
        clf = LogisticRegression(max_iter=5000, class_weight="balanced").fit(sc.transform(X[trm]), origin[trm])
        pr[tem] = clf.predict_proba(sc.transform(X[tem]))[:, 1]
    ok = mask & ~np.isnan(pr)
    aucs[subset] = {"n": int(ok.sum()), "synthetic_share": float(origin[ok].mean()),
                    "auc_origin": float(roc_auc_score(origin[ok], pr[ok])) if len(set(origin[ok])) == 2 else None}
(out / "artifact_probe.json").write_text(json.dumps(aucs, indent=1))
print("artifact probe", aucs)
