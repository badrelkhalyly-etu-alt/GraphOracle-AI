#!/usr/bin/env python3
"""EXP-S3-02 — Why abstention thresholds fail to transfer, and label-free alternatives (development data only).

Source: frozen S2 candidate (F_simplex, trained on all GO-D4J Lang) and its inner OOF scores.
Development targets (all already inspected; none is used as confirmation): Math-dev (executed, mixed), E4 (constructed,
mixed, execution withheld), E1 v1 (valid only, executed method-level), E3 (LLM Lang), E3b (LLM Math).
Rules compared: frozen global tau; coverage-targeted label-free tau (target coverage = source inner-OOF coverage);
probability quantile mapping (target p mapped through source CDF, then frozen tau); class-specific thresholds;
Bayes cost rule (S1 hypothetical costs); uncertainty-adjusted ranking (confidence minus channel disagreement) at
the coverage-targeted level.
Selection criterion (stated before running): highest mean coverage over mixed development targets subject to mean
selective risk <= 0.15 on those targets; ties broken by lower FRR on the valid-only targets.
Diagnosis: source vs target distributions of channel decision values and of the fused confidence.
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "java-analyzer"), str(ROOT / "decision-engine"), str(ROOT / "experiments"),
                str(ROOT / "campaign/experiments")]
from run_experiments import load, dedupe  # noqa: E402
import fusionlib  # noqa: E402
from fusionlib import classwise_thresholds, decide  # noqa: E402
from goengine import metrics as MT  # noqa: E402

OUT = ROOT / "campaign/results/EXP-S3-02"
OUT.mkdir(parents=True, exist_ok=True)
FROZEN = json.loads((ROOT / "campaign/models/FROZEN.json").read_text())
cand = pickle.loads((ROOT / "campaign/models" / FROZEN["candidate_F_simplex"]["file"]).read_bytes())


def jload(path):
    return [i for f in sorted(Path(path).glob("*.json")) for i in json.loads(f.read_text()).get("instances", [])]


src, _ = load([ROOT / "datasets/processed/lang"])
src, _ = dedupe(src)
y_src = np.array([1 if i["label"] == "VALID" else 0 for i in src])
Zin = np.column_stack([cand.models[c].z_oof for c in cand.channels])
p_src = cand.fusion.predict(Zin, np.zeros((len(Zin), 1)))
conf_src = np.maximum(p_src, 1 - p_src)
tau = FROZEN["candidate_F_simplex"]["tau_fixed"]
cov_src = float(np.mean(conf_src >= tau))
tv, ti = classwise_thresholds(p_src, y_src)
TGT = {
    "Math_dev": load([ROOT / "datasets/processed/math"])[0],
    "E4": jload(ROOT / "datasets/processed/external_gitbug_e4"),
    "E1": jload(ROOT / "datasets/processed/external_gitbug"),
    "E3_llm_lang": load([ROOT / "datasets/processed/llm_lang"])[0],
    "E3b_llm_math": jload(ROOT / "datasets/processed/llm_math"),
}
for v in TGT.values():
    for i in v:
        i.setdefault("coverage", {})


def disagreement(Z):
    P = 1 / (1 + np.exp(-Z))
    return P.max(1) - P.min(1)


def topk(score, c):
    k = int(round(c * len(score)))
    d = np.zeros(len(score), bool)
    d[np.argsort(-score, kind="stable")[:k]] = True
    return d


rows, diag = [], []
src_sorted = np.sort(p_src)
for name, insts in TGT.items():
    y = np.array([1 if i["label"] == "VALID" else 0 for i in insts])
    Z = cand.decision_values(insts)
    p = cand.fusion.predict(Z, np.zeros((len(Z), 1)))
    conf = np.maximum(p, 1 - p)
    dis = disagreement(Z)
    for c, ch in enumerate(cand.channels):
        diag.append({"target": name, "channel": ch, "mean_z": Z[:, c].mean(), "sd_z": Z[:, c].std(),
                     "src_mean_z": Zin[:, c].mean(), "src_sd_z": Zin[:, c].std()})
    diag.append({"target": name, "channel": "fused_conf", "mean_z": conf.mean(), "sd_z": conf.std(),
                 "src_mean_z": conf_src.mean(), "src_sd_z": conf_src.std(),
                 "share_exec_NA": float(np.mean([i["exec_buggy"] in ("NA", None) for i in insts]))})
    verdict = (p >= 0.5).astype(float)
    # quantile mapping of p through the source CDF
    ranks = np.searchsorted(np.sort(p), p, side="right") / len(p)
    p_q = np.quantile(src_sorted, np.clip(ranks, 0, 1))
    rules = {
        "frozen_tau": decide("fixed", p, tau),
        "coverage_targeted": np.where(topk(conf, cov_src), verdict, np.nan),
        "quantile_mapped": decide("fixed", p_q, tau),
        "class_specific": decide("classwise", p, (tv, ti)),
        "bayes_S1": decide("bayes_S1", p, None),
        "uncertainty_adjusted": np.where(topk(conf - 0.5 * dis, cov_src), verdict, np.nan),
    }
    for rn, yh in rules.items():
        m = MT.selective_metrics(y, yh)
        m.pop("confusion")
        mixed = (y == 0).sum() >= 10 and (y == 1).sum() >= 10
        rows.append({"target": name, "rule": rn, "n": len(y), "n_invalid": int((y == 0).sum()), "mixed": mixed,
                     "coverage": m["decision_coverage"], "selective_risk": m["selective_risk"] if mixed else np.nan,
                     "FAR": m["false_acceptance_rate"] if (y == 0).sum() >= 10 else np.nan,
                     "FRR": m["false_rejection_rate"], "HRR": m["human_review_rate"]})
R = pd.DataFrame(rows)
R.to_csv(OUT / "rules_by_target.csv", index=False)
pd.DataFrame(diag).to_csv(OUT / "distribution_shift.csv", index=False)
mixed = R[R.mixed]
valid_only = R[~R.mixed]
S = mixed.groupby("rule")[["coverage", "selective_risk", "FAR", "FRR"]].mean().join(
    valid_only.groupby("rule")[["coverage", "FRR"]].mean().add_prefix("validonly_"))
ok = S[S.selective_risk <= 0.15]
choice = (ok.sort_values(["coverage", "validonly_FRR"], ascending=[False, True]).index[0] if len(ok) else "none")
S.to_csv(OUT / "selection_summary.csv")
json.dump({"source_coverage": cov_src, "tau": tau, "tau_V": tv, "tau_I": ti, "selected_rule": choice,
           "criterion": "max mean coverage on mixed dev targets s.t. mean selective risk <= 0.15; tie: valid-only FRR"},
          open(OUT / "selection.json", "w"), indent=1)
pd.set_option("display.width", 220)
print(R.round(3).to_string())
print(S.round(3).to_string())
print("selected:", choice)
print(pd.DataFrame(diag).round(3).to_string())
