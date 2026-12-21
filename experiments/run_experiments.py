#!/usr/bin/env python3
"""Main evaluation: RQ1-RQ4, baselines B1-B7, ablations A1-A4.

Protocol (docs/methodology/evaluation-protocol.md), frozen before the first run:
  * unit of independence = *bug component*: bugs are merged (union-find) when they share
    a trigger test method or a focal method, so near-duplicate oracles never straddle
    partitions; exact duplicate oracles are removed before splitting;
  * repeated grouped cross-validation: R=5 repetitions x K=5 folds over components;
  * inside each training part, an inner grouped 4-fold CV over components yields
    out-of-fold validation predictions; C, Platt calibration and the abstention threshold
    are chosen on them only and frozen before touching the outer test fold (baseline
    thresholds are chosen on the training part);
  * all methods see exactly the same instances in every fold.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "java-analyzer"), str(ROOT / "decision-engine")]

from goengine import models as M  # noqa: E402
from goengine import metrics as MT  # noqa: E402

PROB_METHODS = ["X_execOnly", "B5_text", "B6_graph", "B7_full", "A1_noCFG", "A2_noReq", "A3_noExec", "A4_noCalib"]


def load(project_dirs: list[Path]):
    insts, bugs_log = [], []
    for d in project_dirs:
        for f in sorted(d.glob("*.json"), key=lambda p: int(p.stem.split("-")[1])):
            js = json.loads(f.read_text())
            bugs_log.append({k: js.get(k) for k in ("project", "bug", "status", "reason", "n_instances",
                                                    "n_dev_assertions", "excluded_oracles", "seconds",
                                                    "report_id", "revision_buggy", "revision_fixed")})
            if js.get("status") == "ok":
                insts.extend(js["instances"])
    return insts, pd.DataFrame(bugs_log)


def dedupe(insts):
    seen, out, dropped = set(), [], 0
    for i in insts:
        key = (" ".join(i["assert_text"].split()), i["focal"]["signature"], i["exec_buggy"], i["requirement"][:200])
        if key in seen:
            dropped += 1
            continue
        seen.add(key)
        out.append(i)
    return out, dropped


def components(insts) -> dict[str, str]:
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        parent[find(a)] = find(b)

    first = {}
    for i in insts:
        b = i["bug"]
        find(b)
        for key in (f"T:{i['test_class']}::{i['test_method']}", f"F:{i['focal']['file']}::{i['focal']['signature']}"):
            if key in first:
                union(b, first[key])
            else:
                first[key] = b
    return {i["bug"]: find(i["bug"]) for i in insts}


def split_groups(groups: np.ndarray, k: int, rng) -> list[np.ndarray]:
    uniq = np.array(sorted(set(groups)))
    rng.shuffle(uniq)
    folds = np.array_split(uniq, k)
    return [np.isin(groups, f) for f in folds]


def run_fold(train, ytr, gtr, test, seed: int, mut_available: bool):
    out, info, fitted = {}, {}, {}
    # deterministic / operational baselines (thresholds chosen on training data only)
    out["B1_passfail"] = (M.b1_passfail(test), None)
    t2 = M.fit_b2_coverage(train, ytr)
    out["B2_coverage"] = (M.b2_coverage(test, t2), None)
    info["B2_tau"] = t2
    if mut_available:
        t3 = M.fit_b3_mutation(train, ytr)
        out["B3_mutation"] = (M.b3_mutation(test, t3), None)
        info["B3_tau"] = t3
    b4 = M.b4_rules(test)
    out["B4_rules"] = (b4, None)
    out["B4_rules+B1"] = (np.where(np.isnan(b4), M.b1_passfail(test), b4), None)
    for name in PROB_METHODS:
        pm = M.ProbModel(view=name).fit(train, ytr, gtr, seed=seed)
        t0 = time.perf_counter()
        p = pm.predict_proba(test)
        lat = (time.perf_counter() - t0) / max(1, len(test)) * 1000
        conf = np.maximum(p, 1 - p)
        yhat = np.where(conf >= pm.tau, (p >= 0.5).astype(float), np.nan) if pm.abstain else (p >= 0.5).astype(float)
        out[name] = (yhat, p)
        fitted[name] = pm
        info[f"{name}_tau"] = pm.tau
        info[f"{name}_C"] = pm.C
        info[f"{name}_platt_a"] = pm.platt[0]
        info[f"{name}_fit_s"] = pm.fit_seconds
        info[f"{name}_latency_ms"] = lat
    return out, info, fitted


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", nargs="+", default=[str(ROOT / "datasets/processed/lang")])
    ap.add_argument("--repeats", type=int, default=5)
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--seed", type=int, default=20261221)
    ap.add_argument("--out", default=str(ROOT / "results"))
    args = ap.parse_args()
    out = Path(args.out)
    for sub in ("raw", "processed", "tables", "figures"):
        (out / sub).mkdir(parents=True, exist_ok=True)

    insts, bug_log = load([Path(d) for d in args.data])
    bug_log.to_csv(out / "processed/bug_inclusion_log.csv", index=False)
    insts, n_dup = dedupe(insts)
    comp = components(insts)
    for i in insts:
        i["component"] = comp[i["bug"]]
    y = np.array([1 if i["label"] == "VALID" else 0 for i in insts])
    groups = np.array([i["component"] for i in insts])
    bugs = np.array([i["bug"] for i in insts])
    mut_available = sum(1 for i in insts if i.get("mutation_score") is not None) > 0.5 * len(insts)  # undefined score (all mutants stillborn) is treated as 0

    desc = {
        "n_instances": len(insts), "n_duplicates_removed": n_dup,
        "n_bugs_included": int(len(set(bugs))), "n_components": int(len(set(groups))),
        "n_valid": int(y.sum()), "n_invalid": int((1 - y).sum()),
        "by_variant_and_cell": pd.crosstab([pd.Series([i["variant"] for i in insts], name="variant")],
                                           pd.Series([i["label_cell"] for i in insts], name="cell")).to_dict(),
        "mutation_available": bool(mut_available),
        "bugs_considered": int(len(bug_log)), "bugs_excluded": int((bug_log.status != "ok").sum()),
    }
    (out / "processed/dataset_summary.json").write_text(json.dumps(desc, indent=1, default=int))
    print(json.dumps({k: v for k, v in desc.items() if k != "by_variant_and_cell"}))

    rows, oof_rows, infos = [], [], []
    for r in range(args.repeats):
        rng = np.random.default_rng(args.seed + r)
        masks = split_groups(groups, args.folds, rng)
        preds: dict[str, tuple[np.ndarray, np.ndarray]] = {}
        for k, te in enumerate(masks):
            tr = ~te
            train = [x for x, m in zip(insts, tr) if m]
            test = [x for x, m in zip(insts, te) if m]
            fold_out, info, fitted = run_fold(train, y[tr], groups[tr], test, args.seed + 101 * r + k, mut_available)
            if r == 0:  # held-out typed decisions of the proposed verifier, for the UI/defense
                from goengine.decisions import LocalDecisionProvider
                prov = LocalDecisionProvider(fitted["B7_full"], model_version=f"B7_full-r0-fold{k}")
                with open(out / "raw/heldout_verifications_B7_r0.jsonl", "a" if k else "w") as fh:
                    for t in test:
                        d = prov.verify(t).to_dict()
                        d["instance_id"] = t["instance_id"]
                        fh.write(json.dumps(d) + "\n")
            infos.append({"repeat": r, "fold": k, "n_test": int(te.sum()), **info})
            idx = np.where(te)[0]
            for name, (yhat, p) in fold_out.items():
                if name not in preds:
                    preds[name] = (np.full(len(insts), np.nan), np.full(len(insts), np.nan))
                preds[name][0][idx] = yhat
                if p is not None:
                    preds[name][1][idx] = p
        for name, (yhat, p) in preds.items():
            m = MT.selective_metrics(y, yhat)
            m.update(MT.bug_detection(bugs, [i["exec_buggy"] for i in insts], y, yhat))
            if not np.all(np.isnan(p)):
                m.update(brier=MT.brier(y, p), ece=MT.ece(y, p), aurc=MT.aurc(y, p),
                         risk_at_cov80=MT.risk_at_coverage(y, p, 0.8),
                         risk_at_cov90=MT.risk_at_coverage(y, p, 0.9),
                         full_cov_accuracy=float(np.mean((p >= 0.5) == y)))
            conf = m.pop("confusion")
            rows.append({"repeat": r, "method": name, **m, **{f"cm_{k}": v for k, v in conf.items()}})
            for j in range(len(insts)):
                oof_rows.append((r, name, insts[j]["instance_id"], insts[j]["bug"], insts[j]["component"],
                                 int(y[j]), insts[j]["exec_buggy"], insts[j]["variant"], yhat[j], p[j]))
    per_rep = pd.DataFrame(rows)
    per_rep.to_csv(out / "raw/metrics_per_repeat.csv", index=False)
    oof = pd.DataFrame(oof_rows, columns=["repeat", "method", "instance_id", "bug", "component", "y",
                                          "exec_buggy", "variant", "yhat", "p_valid"])
    oof.to_csv(out / "raw/oof_predictions.csv.gz", index=False)
    pd.DataFrame(infos).to_csv(out / "raw/fold_info.csv", index=False)

    # ---------------- aggregate tables
    num = per_rep.drop(columns=["repeat"]).groupby("method")
    summary = num.mean(numeric_only=True)
    sd = num.std(numeric_only=True)
    summary.to_csv(out / "tables/summary_mean.csv")
    sd.to_csv(out / "tables/summary_sd.csv")

    # cluster-bootstrap CIs (repeat 0) for headline metrics
    ci_rows = []
    o0 = oof[oof.repeat == 0]
    for name, g in o0.groupby("method"):
        g = g.reset_index(drop=True)
        yy, hh, comps = g.y.values, g.yhat.values, g.component.values

        def stat_far(ix):
            neg = yy[ix] == 0
            return np.nan if neg.sum() == 0 else float(((hh[ix] == 1) & neg).sum() / neg.sum())

        def stat_frr(ix):
            pos = yy[ix] == 1
            return np.nan if pos.sum() == 0 else float(((hh[ix] == 0) & pos).sum() / pos.sum())

        def stat_mf1(ix):
            return MT.selective_metrics(yy[ix], hh[ix])["macro_f1"]

        def stat_effacc(ix):
            return MT.selective_metrics(yy[ix], hh[ix])["accuracy_effective"]

        r = {"method": name}
        for nm, fn in (("macro_f1", stat_mf1), ("far", stat_far), ("frr", stat_frr), ("eff_acc", stat_effacc)):
            lo, hi = MT.cluster_bootstrap(comps, fn, n_boot=1000, seed=1)
            r[f"{nm}_lo"], r[f"{nm}_hi"] = lo, hi
        ci_rows.append(r)
    pd.DataFrame(ci_rows).to_csv(out / "tables/bootstrap_ci_repeat0.csv", index=False)

    # paired comparison B7 vs others at component level (repeat 0): effective accuracy
    from scipy.stats import wilcoxon
    pair_rows = []
    ref = o0[o0.method == "B7_full"].set_index("instance_id")
    for name, g in o0.groupby("method"):
        if name == "B7_full":
            continue
        g = g.set_index("instance_id").loc[ref.index]
        d = pd.DataFrame({"comp": ref.component, "a": (ref.yhat == ref.y).astype(float),
                          "b": (g.yhat == g.y).astype(float)})
        pc = d.groupby("comp")[["a", "b"]].mean()
        diff = pc.a - pc.b
        try:
            stat = wilcoxon(pc.a, pc.b, zero_method="zsplit")
            pval = float(stat.pvalue)
        except ValueError:
            pval = np.nan
        # McNemar (exact) on instance-level correctness
        b01 = int(((d.a == 1) & (d.b == 0)).sum())
        b10 = int(((d.a == 0) & (d.b == 1)).sum())
        from scipy.stats import binomtest
        mc = float(binomtest(min(b01, b10), b01 + b10, 0.5).pvalue) if b01 + b10 else 1.0
        pair_rows.append({"comparison": f"B7_full vs {name}", "components": len(pc),
                          "mean_component_diff_eff_acc": float(diff.mean()),
                          "wilcoxon_p": pval, "mcnemar_B7_only_correct": b01,
                          "mcnemar_other_only_correct": b10, "mcnemar_exact_p": mc})
    pd.DataFrame(pair_rows).to_csv(out / "tables/paired_tests_repeat0.csv", index=False)
    import hashlib
    import platform
    import sklearn
    import subprocess as sp
    h = hashlib.sha256()
    for i in sorted(insts, key=lambda z: z["instance_id"]):
        h.update((i["instance_id"] + i["assert_text"] + i["label"]).encode())
    commit = sp.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip() or None
    (out / "processed/run_manifest.json").write_text(json.dumps({
        "protocol": f"bug-component grouped CV, R={args.repeats} x K={args.folds}, inner grouped 4-fold validation, seed={args.seed}",
        "data": args.data, "dataset_hash": h.hexdigest(), "git_commit": commit,
        "python": platform.python_version(), "sklearn": sklearn.__version__, "numpy": np.__version__,
        "target_risk": 0.10, "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }, indent=1))
    print(summary[["decision_coverage", "selective_risk", "macro_f1", "accuracy_effective",
                   "false_acceptance_rate", "false_rejection_rate"]].round(3).to_string())


if __name__ == "__main__":
    main()
