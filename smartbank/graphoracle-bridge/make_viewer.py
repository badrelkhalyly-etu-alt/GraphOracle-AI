#!/usr/bin/env python3
"""Build the interactive, self-contained GraphOracle-AI viewer (reports/graphoracle_viewer.html) and the
traceability matrix (reports/traceability_matrix.csv) from the bridge output (reports/verification_<variant>.json).

Every graph is derived from extracted evidence only:
  CFG        nodes and edges of goanalyzer.cfg for the focal method (structure; not an input channel of SEV)
  SOEG       the assertion-level relations whose features the frozen SEV consumed (non-zero features only)
  Test Evid. requirement -> focal method -> test -> assertion -> execution outcome -> decision
  Coverage   JaCoCo line counters mapped on CFG nodes (aggregate coverage; no execution path is inferred)
"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SB = HERE.parent
VENDOR = SB / "viewer/vendor"

SOEG_TEXT = {
    "sg_exp_present": ("expected value present", "neutral"),
    "sg_exp_kind_num": ("expected value is numeric", "neutral"), "sg_exp_kind_str": ("expected value is a string", "neutral"),
    "sg_exp_kind_bool": ("expected value is boolean", "neutral"), "sg_exp_kind_null": ("expected value is null", "neutral"),
    "sg_type_mismatch": ("expected kind incompatible with the return type", "contra"),
    "sg_exp_in_doc": ("expected literal appears in the requirement", "support"),
    "sg_doc_example_agree": ("documented example agrees (+1) / disagrees (-1)", "signed"),
    "sg_exp_is_return_const": ("expected equals a literal returned by the method", "support"),
    "sg_exp_near_pred_const": ("expected within 1 of a branch constant", "neutral"),
    "sg_exp_eq_pred_const": ("expected equals a branch constant", "neutral"),
    "sg_arg_is_pred_boundary": ("argument is a boundary of a branch constant", "neutral"),
    "sg_exp_eq_arg": ("expected equals an argument", "neutral"),
    "sg_exp_num_min_dist_arg": ("log distance expected-argument", "neutral"),
    "sg_exp_small_int": ("expected in {-1, 0, 1}", "neutral"),
    "sg_str_charset_from_args": ("share of expected characters found in arguments", "neutral"),
    "sg_str_len_ratio": ("expected length / argument length", "neutral"),
    "sg_str_exp_substring_of_arg": ("expected is a substring of an argument", "neutral"),
    "sg_null_rule_agree": ("documented null rule agrees (+1) / contradicts (-1)", "signed"),
    "sg_doc_never_null_contradict": ("requirement says never null, assertion expects null", "contra"),
    "sg_bool_doc_polarity": ("@return wording matches the asserted polarity", "signed"),
    "sg_doc_throws_on_arg": ("@throws condition matches a null argument", "neutral"),
    "sg_n_constraints": ("number of requirement constraints (log)", "neutral"),
}


def cfg_elements(r):
    cfg, cov = r["cfg"], {int(k): v for k, v in r["coverage"].items()}
    nodes, edges = [], []
    for n in cfg["nodes"]:
        lines = list(range(n["start_line"], n["end_line"] + 1)) if n["start_line"] else []
        counters = [cov[l] for l in lines if l in cov]
        if not lines:
            status = "special"
        elif not counters:
            status = "unavailable"
        else:
            ci = sum(c[1] for c in counters); mb = sum(c[2] for c in counters); cb = sum(c[3] for c in counters)
            status = "uncovered" if ci == 0 else ("partial" if (mb > 0 and cb > 0) else "covered")
        label = n["label"] if len(n["label"]) <= 46 else n["label"][:43] + "..."
        nodes.append({"data": {"id": f"n{n['id']}", "label": f"{n['kind']}\n{label}", "kind": n["kind"],
                               "lines": lines, "cov": status, "stmt": n.get("stmt_type", "")}})
    for i, e in enumerate(cfg["edges"]):
        dst = f"n{e['dst']}"
        if e["kind"] == "EXC":  # layout only: implicit exceptional edges point to local copies of EXC_EXIT (no crossings)
            dst = f"xc{i}"
            nodes.append({"data": {"id": dst, "label": "EXC_EXIT", "kind": "EXC_COPY", "lines": [], "cov": "special", "stmt": ""}})
        edges.append({"data": {"id": f"e{i}", "source": f"n{e['src']}", "target": dst, "kind": e["kind"],
                               "label": e["kind"]}})
    return nodes + edges, cfg.get("metrics", {})


def soeg_elements(r):
    f = r["soeg_features"]
    el = [
        {"data": {"id": "req", "label": f"Requirement\n(Javadoc of {r['focal_method'].split('(')[0]})", "cat": "req"}},
        {"data": {"id": "asr", "label": "Assertion\n" + r["assertion_source"][:60], "cat": "asr"}},
        {"data": {"id": "exp", "label": "Expected\n" + (r["expected"] or "-")[:40], "cat": "val"}},
        {"data": {"id": "act", "label": "Actual expression\n" + (r["actual_expression"] or "-")[:40], "cat": "val"}},
        {"data": {"id": "foc", "label": "Focal method\n" + r["focal_method"][:48], "cat": "struct"}},
        {"data": {"id": "e1", "source": "asr", "target": "exp", "label": "expects", "rel": "neutral"}},
        {"data": {"id": "e2", "source": "asr", "target": "act", "label": "evaluates", "rel": "neutral"}},
        {"data": {"id": "e3", "source": "act", "target": "foc", "label": "calls", "rel": "neutral"}},
        {"data": {"id": "e4", "source": "req", "target": "foc", "label": "documents", "rel": "neutral"}},
    ]
    target = {"sg_exp_in_doc": "req", "sg_doc_example_agree": "req", "sg_null_rule_agree": "req",
              "sg_doc_never_null_contradict": "req", "sg_bool_doc_polarity": "req", "sg_doc_throws_on_arg": "req",
              "sg_type_mismatch": "foc", "sg_exp_is_return_const": "foc", "sg_exp_near_pred_const": "foc",
              "sg_exp_eq_pred_const": "foc", "sg_arg_is_pred_boundary": "foc"}
    k = 5
    for key, tgt in target.items():
        v = f.get(key, 0.0)
        if v == 0:
            continue
        text, pol = SOEG_TEXT[key]
        rel = "support" if (pol == "support" or (pol == "signed" and v > 0)) else ("contra" if (pol == "contra" or (pol == "signed" and v < 0)) else "neutral")
        el.append({"data": {"id": f"e{k}", "source": "exp", "target": tgt, "label": f"{text} [{key}={v:g}]", "rel": rel}})
        k += 1
    return el


def evidence_elements(results, r):
    same = [x for x in results if x["focal_method"] == r["focal_method"]]
    el, seen, links = [], set(), set()

    def node(i, label, cat):
        if i not in seen:
            seen.add(i); el.append({"data": {"id": i, "label": label, "cat": cat}})

    def link(eid, s, t, label):  # one edge per pair of nodes (no superposed parallel edges)
        if (s, t) not in links:
            links.add((s, t)); el.append({"data": {"id": eid, "source": s, "target": t, "label": label, "rel": "neutral"}})
    node("m", "Method\n" + r["focal_method"].split("(")[0], "struct")
    for j, x in enumerate(same):
        rq = x["requirement_id"] or "REQ-?"
        node(rq, rq, "req")
        link(f"rq{j}", rq, "m", "specifies")
        t = "t" + x["test_method"]
        node(t, "Test\n" + x["test_method"], "test")
        link(f"mt{j}", "m", t, "tested by")
        a = "a" + x["test_method"] + x["assertion_id"]
        node(a, "Assertion\n" + x["assertion_source"][:44], "asr")
        link(f"ta{j}", t, a, "asserts")
        o = "o" + a
        node(o, "JUnit " + x["junit_status_under_test"], "pass" if x["junit_status_under_test"] == "PASS" else "fail")
        link(f"ao{j}", a, o, "executed")
        d = "d" + a
        node(d, f"{x['action']}\np(valid)={x['probability_valid']:.3f}", "dec_" + x["action"])
        link(f"od{j}", o, d, "SEV decision")
    return el


def main(variant="defective", reports=None):
    rep = Path(reports) if reports else SB / "reports"
    data = json.loads((rep / f"verification_{variant}.json").read_text(encoding="utf-8"))
    res = data["results"]
    items = []
    for i, r in enumerate(res):
        cfg_el, metrics = cfg_elements(r)
        items.append({"i": i, "title": f"{r['test_class'].split('.')[-1]}.{r['test_method']}", "r": r,
                      "cfg": cfg_el, "metrics": metrics, "soeg": soeg_elements(r), "tev": evidence_elements(res, r)})
    libs = "\n".join(f"<script>{(VENDOR / f).read_text(encoding="utf-8")}</script>" for f in
                     ("cytoscape.min.js", "dagre.min.js", "cytoscape-dagre.js", "cytoscape-svg.js"))
    html = (HERE / "viewer_template.html").read_text(encoding="utf-8")
    html = html.replace("/*__LIBS__*/", libs).replace("__DATA__", json.dumps({"meta": data["meta"], "items": items,
                                                                          "run": rep.name if reports else None}))
    out = rep / f"graphoracle_viewer_{variant}.html"
    out.write_text(html, encoding="utf-8")
    # traceability matrix
    with open(rep / f"traceability_matrix_{variant}.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["requirement_id", "java_class", "java_method", "junit_test", "assertion", "expected_business_behaviour",
                    "execution_outcome", "graphoracle_probability", "graphoracle_decision", "reference_label", "category"])
        for r in res:
            w.writerow([r["requirement_id"], r["java_class"], r["focal_method"], f"{r['test_class'].split('.')[-1]}.{r['test_method']}",
                        r["assertion_source"], r["scenario"], r["junit_status_under_test"], r["probability_valid"], r["action"],
                        r["ground_truth"]["label"], r["category"]])
    print(out, len(items))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "defective", sys.argv[2] if len(sys.argv) > 2 else None)
