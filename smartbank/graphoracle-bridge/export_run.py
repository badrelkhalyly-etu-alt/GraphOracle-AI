#!/usr/bin/env python3
"""Export the artefacts of one GraphOracle-AI run directory (reports/<mode>/<run-id>/) from the REAL bridge output.

Inputs : <run>/verification_<variant>.json written by go_bridge.py (frozen SEV; nothing is recomputed here).
Outputs: assertions.csv, predictions.csv, decisions.json, execution_metrics.json, cfg/*.dot|svg, soeg/*.dot|svg,
         verification_report.html, SHA256SUMS.txt (written last by run_analysis.py).
Every displayed probability/decision is read from the bridge output and labelled "Recorded inference results".
"""
from __future__ import annotations

import csv
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sb_metrics import summarize  # noqa: E402

ACTION_COLOR = {"ACCEPT": "#15803D", "REJECT": "#B91C1C", "HUMAN_REVIEW": "#C2410C", "BUG_FINDING": "#1D4ED8"}
EDGE_STYLE = {"TRUE": 'color="#15803D" fontcolor="#15803D" label="TRUE"', "FALSE": 'color="#B91C1C" fontcolor="#B91C1C" label="FALSE"',
              "SEQ": 'color="#374151"', "RETURN": 'color="#374151" label="return"',
              "EXC": 'color="#9CA3AF" style=dashed label="exc"', "THROW": 'color="#7C2D12" label="throw"'}
NODE_SHAPE = {"ENTRY": "oval", "EXIT": "oval", "EXC_EXIT": "oval", "COND": "diamond", "THROW": "box",
              "STMT": "box", "RETURN": "box", "CATCH": "box"}


def uid(r):
    return f"{r['test_class']}::{r['assertion_id']}"


def slug(s):
    # no dots: file names must not be mistaken for extensions (e.g. AccountService.withdraw(...))
    return re.sub(r"[^A-Za-z0-9_-]+", "_", s).strip("_")[:120]


def q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def cfg_dot(r):
    """CFG of the focal method exactly as extracted by goanalyzer.cfg; JaCoCo line counters of the implementation
    under test are overlaid (aggregate over the test method; no execution path is inferred)."""
    cfg = r["cfg"]; cov = {int(k): v for k, v in (r.get("coverage") or {}).items()}
    out = [f"digraph CFG {{", 'graph [rankdir=TB fontname="Helvetica" fontsize=11 labelloc=t '
           f'label={q("CFG of " + cfg["method"] + "  (goanalyzer.cfg; not an input of the frozen SEV)")}];',
           'node [fontname="Helvetica" fontsize=9 style=filled]; edge [fontname="Helvetica" fontsize=8];']
    for n in cfg["nodes"]:
        lines = range(n["start_line"], n["end_line"] + 1) if n["start_line"] else []
        cs = [cov[l] for l in lines if l in cov]
        if not lines:
            fill = "#E5E7EB"
        elif not cs:
            fill = "#FFFFFF"
        else:
            ci = sum(c[1] for c in cs); mb = sum(c[2] for c in cs); cb = sum(c[3] for c in cs)
            fill = "#FECACA" if ci == 0 else ("#FDE68A" if (mb > 0 and cb > 0) else "#BBF7D0")
        lab = n["label"] if len(n["label"]) <= 60 else n["label"][:57] + "..."
        ln = f"L{n['start_line']}" + (f"-{n['end_line']}" if n["end_line"] != n["start_line"] else "") if n["start_line"] else ""
        out.append(f'n{n["id"]} [shape={NODE_SHAPE.get(n["kind"], "box")} fillcolor="{fill}" '
                   f'label={q(n["kind"] + (" " + ln if ln else "") + chr(10) + lab)}];')
    for e in cfg["edges"]:
        out.append(f'n{e["src"]} -> n{e["dst"]} [{EDGE_STYLE.get(e["kind"], "")}];')
    m = cfg.get("metrics", {})
    out.append(f'legend [shape=note fillcolor="#F9FAFB" label={q("nodes=%s edges=%s  V(G)=%s  decisions=%s  loops=%s  exc-edges=%s" % (m.get("n_nodes"), m.get("n_edges"), m.get("cyclomatic_graph"), m.get("cyclomatic_decisions"), m.get("n_loops"), m.get("n_exc_edges")) + chr(10) + "fill: green covered, yellow partially covered branch, red not covered, white no counter")}];')
    out.append("}")
    return "\n".join(out)


SOEG_TARGET = {"sg_exp_in_doc": "req", "sg_doc_example_agree": "req", "sg_null_rule_agree": "req",
               "sg_doc_never_null_contradict": "req", "sg_bool_doc_polarity": "req", "sg_doc_throws_on_arg": "req",
               "sg_type_mismatch": "foc", "sg_exp_is_return_const": "foc", "sg_exp_near_pred_const": "foc",
               "sg_exp_eq_pred_const": "foc", "sg_arg_is_pred_boundary": "foc"}


def soeg_dot(r):
    """Assertion-level SOEG view: the 23 sg_* features the frozen SEV consumed for this oracle (relational features that
    fired are drawn as edges from the expected value; the full vector is listed). Labels/outcomes are not features."""
    f = r["soeg_features"]
    out = ["digraph SOEG {", 'graph [rankdir=LR fontname="Helvetica" fontsize=11 labelloc=t '
           f'label={q("SOEG evidence of " + r["test_method"] + "  (features consumed by the frozen SEV)")}];',
           'node [fontname="Helvetica" fontsize=9 style=filled shape=box]; edge [fontname="Helvetica" fontsize=8];',
           f'req [fillcolor="#FEF3C7" label={q("Requirement (Javadoc)" + chr(10) + (r.get("requirement_id") or "") )}];',
           f'asr [fillcolor="#E0E7FF" label={q("Assertion" + chr(10) + r["assertion_source"][:70])}];',
           f'exp [fillcolor="#DBEAFE" label={q("Expected value" + chr(10) + (r["expected"] or "-")[:50])}];',
           f'act [fillcolor="#DBEAFE" label={q("Actual expression" + chr(10) + (r["actual_expression"] or "-")[:50])}];',
           f'foc [fillcolor="#D1FAE5" label={q("Focal method" + chr(10) + r["focal_method"][:60])}];',
           'asr -> exp [label="expects"]; asr -> act [label="evaluates"]; act -> foc [label="calls"]; req -> foc [label="documents"];']
    fired = []
    for k, tgt in SOEG_TARGET.items():
        v = f.get(k, 0.0)
        if v:
            col = "#15803D" if v > 0 and k not in ("sg_type_mismatch", "sg_doc_never_null_contradict") else "#B91C1C"
            out.append(f'exp -> {tgt} [color="{col}" fontcolor="{col}" label={q(f"{k}={v:g}")}];'); fired.append(k)
    vec = "\\l".join(f"{k} = {v:.3g}" for k, v in f.items()) + "\\l"
    out.append(f'vec [shape=note fillcolor="#F9FAFB" label="SOEG feature vector\\l{vec}"];')
    out.append(f'note [shape=plaintext fillcolor="white" label={q("relational features fired: " + (", ".join(fired) if fired else "none"))}];')
    out.append("}")
    return "\n".join(out)


def render(dot_text, path: Path, dot_bin):
    dot_file, svg_file = Path(str(path) + ".dot"), Path(str(path) + ".svg")
    dot_file.write_text(dot_text, encoding="utf-8")
    if dot_bin:
        subprocess.run([dot_bin, "-Tsvg", str(dot_file), "-o", str(svg_file)], check=False)


def export(run: Path):
    dot_bin = shutil.which("dot")
    variants = [v for v in ("defective", "correct") if (run / f"verification_{v}.json").exists()]
    if not variants:
        sys.exit(f"no verification_<variant>.json in {run}")
    data = {v: json.loads((run / f"verification_{v}.json").read_text(encoding="utf-8")) for v in variants}
    (run / "cfg").mkdir(exist_ok=True); (run / "soeg").mkdir(exist_ok=True)
    # assertions (static, identical for both variants: same oracle sources)
    first = data[variants[0]]["results"]
    with open(run / "assertions.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["assertion_uid", "test_class", "test_method", "assertion_id", "assertion_source", "expected",
                    "actual_expression", "focal_method", "focal_file", "focal_start_line", "focal_end_line", "requirement_id"])
        for r in first:
            w.writerow([uid(r), r["test_class"], r["test_method"], r["assertion_id"], r["assertion_source"], r["expected"],
                        r["actual_expression"], r["focal_method"], r["focal_file"], r["focal_lines"][0], r["focal_lines"][1],
                        r["requirement_id"]])
    with open(run / "predictions.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["variant_under_test", "assertion_uid", "junit_status", "probability_valid", "text_z", "soeg_z",
                    "execution_z", "tau_V", "tau_I", "verdict", "action", "reference_label_evaluation_only"])
        for v in variants:
            for r in data[v]["results"]:
                z = r["channel_decision_values"]
                w.writerow([v, uid(r), r["junit_status_under_test"], r["probability_valid"], z["text"], z["soeg"],
                            z["execution"], r["thresholds"]["tau_V"], r["thresholds"]["tau_I"], r["verdict"], r["action"],
                            r["ground_truth"]["label"]])
    decisions = {"label": "Recorded inference results of the frozen GraphOracle-AI SEV (independent educational demonstration)",
                 "run": run.name}
    metrics = {"label": "Independent educational demonstration - not part of the original scientific benchmark.", "run": run.name}
    for v in variants:
        meta, res = data[v]["meta"], data[v]["results"]
        decisions[v] = {"meta": {k: meta[k] for k in meta if k != "graphoracle_repo"},
                        "decisions": [{"assertion_uid": uid(r), "junit": r["junit_status_under_test"],
                                       "probability_valid": r["probability_valid"], "verdict": r["verdict"],
                                       "action": r["action"]} for r in res]}
        metrics[v] = {**summarize(res), "excluded": meta.get("excluded", []),
                      "bridge_execution_seconds": meta.get("execution_seconds"),
                      "inference_ms_per_assertion": meta.get("inference_ms_per_assertion"),
                      "stage_seconds": meta.get("stage_seconds", {}),
                      "cfg_methods": len({r["focal_method"] for r in res}),
                      "cfg_nodes_total_unique_methods": sum({r["focal_method"]: r["cfg"]["metrics"]["n_nodes"] for r in res}.values()),
                      "cfg_edges_total_unique_methods": sum({r["focal_method"]: r["cfg"]["metrics"]["n_edges"] for r in res}.values()),
                      "java_classes_analysed": len({r["java_class"] for r in res}),
                      "test_classes": len({r["test_class"] for r in res}),
                      "test_methods": len({r["test_class"] + "::" + r["test_method"] for r in res})}
        seen = set()
        for r in res:
            m = r["focal_method"]
            if m not in seen:
                seen.add(m); render(cfg_dot(r), run / "cfg" / f"{v}__{slug(m)}", dot_bin)
            render(soeg_dot(r), run / "soeg" / f"{v}__{slug(r['test_method'])}__{slug(r['assertion_id'])}", dot_bin)
    (run / "decisions.json").write_text(json.dumps(decisions, indent=1), encoding="utf-8")
    (run / "execution_metrics.json").write_text(json.dumps(metrics, indent=1, default=float), encoding="utf-8")
    write_html(run, data, metrics, variants)
    return variants


def write_html(run, data, metrics, variants):
    e = html.escape
    parts = ["<!DOCTYPE html><html><head><meta charset='utf-8'><title>GraphOracle-AI verification report</title>",
             "<style>body{font-family:Segoe UI,Helvetica,Arial,sans-serif;margin:24px;color:#111827}h1{color:#0B1F3A}"
             "table{border-collapse:collapse;font-size:12px;margin:8px 0 18px}td,th{border:1px solid #D1D5DB;padding:3px 6px}"
             "th{background:#0B1F3A;color:#fff}.b{display:inline-block;padding:1px 6px;border-radius:8px;color:#fff;font-size:11px}"
             ".tag{background:#FEF3C7;border:1px solid #F59E0B;padding:6px 10px;border-radius:6px}</style></head><body>",
             "<h1>GraphOracle-AI — verification report</h1>",
             f"<p class='tag'><b>Recorded inference results</b> — run <code>{e(run.name)}</code>, frozen SEV. "
             "Independent educational demonstration — not part of the original scientific benchmark. "
             "Reference labels come from the correct implementation and are used for evaluation only.</p>"]
    for v in variants:
        meta = data[v]["meta"]; m = metrics[v]
        parts.append(f"<h2>Implementation under test: {e(v)}</h2><p>Model <code>{e(meta['model_file'])}</code>, SHA-256 "
                     f"<code>{e(meta['sha256'])}</code>; weights {e(json.dumps(meta['fusion_weights']))}; "
                     f"τ<sub>V</sub>={meta['tau_V']}, τ<sub>I</sub>={meta['tau_I']}; generated {e(meta['generated_at'])}; "
                     f"bridge execution {meta.get('execution_seconds')} s; inference {meta.get('inference_ms_per_assertion')} ms/assertion.</p>")
        parts.append("<table><tr><th>ACCEPT</th><th>REJECT</th><th>BUG_FINDING</th><th>HUMAN_REVIEW</th><th>FAR</th><th>FRR</th>"
                     "<th>HRR</th><th>bug-revealing kept</th><th>auto bug detection</th></tr><tr>" +
                     "".join(f"<td>{m['actions'][a]}</td>" for a in ("ACCEPT", "REJECT", "BUG_FINDING", "HUMAN_REVIEW")) +
                     "".join(f"<td>{(m['sev_operational'][k] if m['sev_operational'][k] is not None else float('nan')):.3f}</td>"
                             for k in ("FAR", "FRR", "HRR", "bugrev_kept", "auto_bug_det")) + "</tr></table>")
        parts.append("<table><tr><th>#</th><th>Test</th><th>Assertion</th><th>JUnit</th><th>p(valid)</th><th>text z</th>"
                     "<th>SOEG z</th><th>exec z</th><th>Verdict</th><th>Action</th><th>Reference (eval.)</th></tr>")
        for i, r in enumerate(data[v]["results"], 1):
            z = r["channel_decision_values"]
            parts.append(f"<tr><td>{i}</td><td>{e(r['test_class'].split('.')[-1])}.{e(r['test_method'])}</td>"
                         f"<td><code>{e(r['assertion_source'])}</code></td><td>{r['junit_status_under_test']}</td>"
                         f"<td>{r['probability_valid']:.4f}</td><td>{z['text']}</td><td>{z['soeg']}</td><td>{z['execution']}</td>"
                         f"<td>{r['verdict']}</td><td><span class='b' style='background:{ACTION_COLOR[r['action']]}'>{r['action']}</span></td>"
                         f"<td>{r['ground_truth']['label']} ({r['ground_truth']['cell']})</td></tr>")
        parts.append("</table>")
    parts.append("</body></html>")
    (run / "verification_report.html").write_text("".join(parts), encoding="utf-8")


def sha256sums(run: Path):
    lines = []
    for p in sorted(run.rglob("*")):
        if p.is_file() and p.name != "SHA256SUMS.txt":
            lines.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(run).as_posix()}")
    (run / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    r = Path(sys.argv[1]); export(r); sha256sums(r); print("exported", r)
