#!/usr/bin/env python3
"""EXP-S4-02 — Seed sensitivity and learning curves on the Lang development corpus (development data only).

Configurations: CV = concatenated verifier (original, view B7_full); LFV = late-fusion verifier (text + graph +
execution); SEV = semantic-evidence verifier (text + SOEG + execution). Grouped 5-fold CV by bug component.
Seed sensitivity: 5 partition seeds (20261221..20261225), 1 repeat each. Learning curve: seed 20261221,
training restricted to 25/50/75/100 % of the training components (random subset, fixed seed).
Metrics on the pooled out-of-fold predictions: AURC, FAR at matched coverage 0.40 (per fold), Brier.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "java-analyzer"), str(ROOT / "decision-engine"), str(ROOT / "experiments"),
                str(ROOT / "campaign/experiments")]
from run_experiments import load, dedupe, components, split_groups  # noqa: E402
from goengine import models as M  # noqa: E402
from goengine import metrics as MT  # noqa: E402
from fusionlib import LateFusionModel, SOEGFusionModel  # noqa: E402

OUT = ROOT / "campaign/results/EXP-S4-02"
OUT.mkdir(parents=True, exist_ok=True)
insts, _ = load([ROOT / "datasets/processed/lang"])
insts, _ = dedupe(insts)
comp = components(insts)
for i in insts:
    i["component"] = comp[i["bug"]]
y = np.array([1 if i["label"] == "VALID" else 0 for i in insts])
groups = np.array([i["component"] for i in insts])


def fit_all(train, ytr, gtr, seed):
    cv = M.ProbModel(view="B7_full").fit(train, ytr, gtr, seed=seed)
    lfv = LateFusionModel(("s", "g", "e")).fit(train, ytr, gtr, seed=seed)
    sev = SOEGFusionModel().fit(train, ytr, gtr, seed=seed)
    return {"CV": cv.predict_proba, "LFV": lfv.predict_proba, "SEV": sev.predict_proba}


def run(seed, frac=1.0, tag="seed"):
    rows = []
    masks = split_groups(groups, 5, np.random.default_rng(seed))
    rng = np.random.default_rng(seed + 7)
    for k, te in enumerate(masks):
        tr = ~te
        if frac < 1.0:
            ug = np.array(sorted(set(groups[tr])))
            keep = rng.choice(ug, max(2, int(round(frac * len(ug)))), replace=False)
            tr = tr & np.isin(groups, keep)
        train = [x for x, m in zip(insts, tr) if m]
        test = [x for x, m in zip(insts, te) if m]
        preds = fit_all(train, y[tr], groups[tr], seed + k)
        for name, fn in preds.items():
            p = fn(test)
            for i, pp in zip(test, p):
                rows.append((tag, seed, frac, k, name, i["instance_id"], i["component"], int(i["label"] == "VALID"), pp))
        print(tag, seed, frac, k, flush=True)
    return rows


def summarise(df):
    out = []
    for key, g in df.groupby(["tag", "seed", "frac", "method"]):
        far = []
        for _, x in g.groupby("fold"):
            conf = np.maximum(x.p, 1 - x.p).values
            kk = int(round(0.4 * len(x)))
            d = np.zeros(len(x), bool)
            d[np.argsort(-conf, kind="stable")[:kk]] = True
            far.append((np.sum(d & (x.p.values >= 0.5) & (x.y.values == 0)), (x.y == 0).sum()))
        far = np.array(far)
        out.append(dict(zip(["tag", "seed", "frac", "method"], key), n_train_frac=key[2],
                        AURC=MT.aurc(g.y.values, g.p.values), brier=MT.brier(g.y.values, g.p.values),
                        FAR40=far[:, 0].sum() / far[:, 1].sum()))
    return pd.DataFrame(out)


rows = []
for s in range(20261221, 20261226):
    rows += run(s, 1.0, "seed")
for f in (0.25, 0.5, 0.75):
    rows += run(20261221, f, "learning_curve")
df = pd.DataFrame(rows, columns=["tag", "seed", "frac", "fold", "method", "instance_id", "component", "y", "p"])
df.to_csv(OUT / "predictions.csv.gz", index=False)
S = summarise(df)
S.to_csv(OUT / "summary.csv", index=False)
seed = S[S.tag == "seed"]
print(seed.groupby("method")[["AURC", "FAR40", "brier"]].agg(["mean", "std", "min", "max"]).round(3).to_string())
lc = pd.concat([S[S.tag == "learning_curve"], seed[seed.seed == 20261221].assign(frac=1.0)])
print(lc.pivot_table(index="frac", columns="method", values=["AURC", "FAR40"]).round(3).to_string())
# paired seed-level differences (effect sizes)
pv = seed.pivot(index="seed", columns="method", values=["AURC", "FAR40"])
for met in ["AURC", "FAR40"]:
    for a, b in [("SEV", "CV"), ("LFV", "CV"), ("SEV", "LFV")]:
        d = pv[met][a] - pv[met][b]
        print(f"{met} {a}-{b}: mean {d.mean():.4f} sd {d.std():.4f} min {d.min():.4f} max {d.max():.4f} "
              f"d_z {d.mean() / (d.std() + 1e-12):.2f}")
