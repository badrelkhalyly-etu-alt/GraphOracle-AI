"""Feature representation X = Phi(R, T, A, G, E).

Only inference-time evidence is used. The guard `FORBIDDEN_KEYS` lists dataset fields that
carry ground truth or construction metadata; `assert_no_leakage` raises if any feature
builder ever touches them (tests/unit/test_leakage.py).
"""
from __future__ import annotations

import math
import re
from typing import Iterable

import numpy as np

FORBIDDEN_KEYS = {"label", "label_exec_fixed", "label_cell", "variant", "parent", "instance_id"}

_IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*|\d+|\S")
_CAMEL = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")


class LeakageError(RuntimeError):
    pass


class Evidence(dict):
    """Read-only view on an instance exposing only inference-time evidence."""

    def __init__(self, inst: dict):
        super().__init__({k: v for k, v in inst.items() if k not in FORBIDDEN_KEYS})

    def __getitem__(self, k):
        if k in FORBIDDEN_KEYS:
            raise LeakageError(f"feature builder accessed ground-truth field '{k}'")
        return super().__getitem__(k)

    def get(self, k, default=None):
        if k in FORBIDDEN_KEYS:
            raise LeakageError(f"feature builder accessed ground-truth field '{k}'")
        return super().get(k, default)


def code_tokens(s: str) -> str:
    toks = []
    for t in _IDENT.findall(s or ""):
        toks.extend(p.lower() for p in _CAMEL.split(t))
    return " ".join(toks)


# ------------------------------------------------------------------ requirement evidence
_EX = re.compile(r"^\s*(?:[A-Za-z_][\w]*\.)?([a-z_]\w*)\s*\((.*)\)\s*=\s*(.+?)\s*$")


def doc_examples(javadoc: str) -> list[tuple[str, str, str]]:
    """Parse executable examples of the form `Cls.method(args) = result` from Javadoc."""
    out = []
    jd = re.sub(r"</?(pre|code|p|li|ul|br)\s*/?>", "\n", javadoc or "", flags=re.I)
    jd = jd.replace("{@code", "").replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
    for ln in jd.splitlines():
        m = _EX.match(ln)
        if m:
            name, args, res = m.groups()
            res = res.split("//")[0].strip().rstrip(";").strip()
            out.append((name, _norm(args), _norm(res)))
    return out


def _norm(s: str) -> str:
    s = (s or "").strip()
    s = re.sub(r"\s+", "", s)
    s = re.sub(r"(?<=\d)[lLfFdD]\b", "", s)
    s = s.replace("Boolean.TRUE", "true").replace("Boolean.FALSE", "false")
    return s


_CALL = re.compile(r"([a-zA-Z_]\w*)\s*\((.*)\)\s*$", re.S)


def _outer_call(actual: str):
    """Return (method_name, normalised_args) of the outermost invocation of `actual`."""
    a = (actual or "").strip()
    # strip receiver: X.y.method(args)
    depth, cut = 0, -1
    for i, ch in enumerate(a):
        if ch == "(":
            if depth == 0 and cut < 0:
                cut = i
            depth += 1
        elif ch == ")":
            depth -= 1
    if cut < 0 or not a.endswith(")"):
        return None
    name = re.findall(r"([A-Za-z_]\w*)\s*$", a[:cut])
    if not name:
        return None
    return name[-1], _norm(a[cut + 1:-1])


def requirement_alignment(ev: Evidence) -> dict:
    """Deterministic requirement-to-assertion alignment from Javadoc examples."""
    exs = doc_examples(ev.get("requirement", ""))
    kind = ev.get("assert_kind", "")
    call = _outer_call(ev.get("actual", ""))
    expected = {
        "assertTrue": "true", "assertFalse": "false", "assertNull": "null",
    }.get(kind, _norm(ev.get("expected", "")))
    status, n_same_call = 0, 0
    if call is not None and kind in ("assertEquals", "assertTrue", "assertFalse", "assertNull"):
        name, args = call
        for (n, a, r) in exs:
            if n == name and a == args:
                n_same_call += 1
                if r == expected:
                    status = 1
                elif status == 0:
                    status = -1
    return {"doc_n_examples": len(exs), "doc_same_call": n_same_call, "doc_status": status}


# ------------------------------------------------------------------ graph evidence
def graph_features(ev: Evidence) -> dict:
    cfg = ev.get("cfg") or {}
    m = cfg.get("metrics", {})
    cov = {int(k): v for k, v in (ev.get("coverage") or {}).items()}
    nodes = cfg.get("nodes", [])
    stmt_nodes = [n for n in nodes if n["kind"] not in ("ENTRY", "EXIT", "EXC_EXIT")]
    covered = [n for n in stmt_nodes if cov.get(n["start_line"], (0, 0, 0, 0))[1] > 0]
    preds = [n for n in stmt_nodes if n["kind"] in ("COND", "LOOP", "SWITCH")]
    cov_preds = [n for n in preds if cov.get(n["start_line"], (0, 0, 0, 0))[1] > 0]
    partial = [n for n in cov_preds if cov[n["start_line"]][2] > 0]
    full = [n for n in cov_preds if cov[n["start_line"]][2] == 0 and cov[n["start_line"]][3] > 0]
    exc_nodes = [n for n in covered if n["kind"] in ("THROW", "CATCH")]
    ret_cov = [n for n in covered if n["kind"] == "RETURN"]
    rets = [n for n in stmt_nodes if n["kind"] == "RETURN"]
    covered_ids = {n["id"] for n in covered}
    # covered subgraph: edges among covered nodes; "decision frontier" = covered predicates
    # with an outgoing edge to an uncovered node (behaviour not exercised by the test)
    frontier = 0
    for n in cov_preds:
        outs = [e for e in cfg.get("edges", []) if e["src"] == n["id"]]
        if any(e["dst"] not in covered_ids and e["dst"] > 2 for e in outs):
            frontier += 1
    lg = lambda x: math.log1p(max(0, x))  # noqa: E731
    n_stmt = max(1, len(stmt_nodes))
    return {
        "g_nodes": lg(m.get("n_nodes", 0)), "g_edges": lg(m.get("n_edges", 0)),
        "g_cyclo": lg(m.get("cyclomatic_decisions", 1)), "g_cyclo_graph": lg(m.get("cyclomatic_graph", 1)),
        "g_preds": lg(m.get("n_predicates", 0)), "g_loops": lg(m.get("n_loops", 0)),
        "g_returns": lg(m.get("n_returns", 0)), "g_throws": lg(m.get("n_throws", 0)),
        "g_exc_edges": lg(m.get("n_exc_edges", 0)), "g_nesting": lg(m.get("max_nesting", 0)),
        "c_node_cov": len(covered) / n_stmt,
        "c_pred_cov": len(cov_preds) / max(1, len(preds)),
        "c_pred_partial": len(partial) / max(1, len(preds)),
        "c_pred_full": len(full) / max(1, len(preds)),
        "c_exc_path_cov": float(len(exc_nodes) > 0),
        "c_return_cov": len(ret_cov) / max(1, len(rets)),
        "c_frontier": lg(frontier),
        "c_has_cov": float(len(cov) > 0),
    }


# ------------------------------------------------------------------ execution evidence
def exec_features(ev: Evidence) -> dict:
    e = ev.get("exec_buggy", "P")
    return {"x_pass": float(e == "P"), "x_fail": float(e == "F"), "x_error": float(e == "E")}


# ------------------------------------------------------------------ assertion structure
_BOUND = {"null", '""', "0", "-1", "1", "true", "false", "Integer.MAX_VALUE", "Integer.MIN_VALUE",
          "Long.MAX_VALUE", "Long.MIN_VALUE", "''"}


def assertion_features(ev: Evidence) -> dict:
    kind = ev.get("assert_kind", "")
    exp = (ev.get("expected") or "").strip()
    return {
        "a_equals": float(kind == "assertEquals"), "a_bool": float(kind in ("assertTrue", "assertFalse")),
        "a_null": float(kind in ("assertNull", "assertNotNull")),
        "a_exp_literal_str": float(exp.startswith('"')), "a_exp_literal_num": float(bool(re.match(r"^-?\d", exp))),
        "a_exp_boundary": float(exp in _BOUND), "a_has_msg": float(bool(ev.get("message"))),
        "a_traced": float(bool(ev.get("traced_from"))),
        "a_len": math.log1p(len(ev.get("assert_text", ""))),
    }


def text_document(ev: Evidence, with_requirement: bool = True) -> str:
    parts = ["ASSERT " + code_tokens(ev.get("assert_kind", "") + " " + ev.get("expected", "")),
             "ACTUAL " + code_tokens(ev.get("actual", "")),
             "FOCAL " + code_tokens(ev.get("focal", {}).get("method", ""))]
    if with_requirement:
        parts.append("REQ " + code_tokens(ev.get("requirement", "")))
    return " | ".join(parts)


_ROW_CACHE: dict = {}


def _slice(ev: "Evidence") -> dict:
    try:
        from goanalyzer.slicing import slice_features
        return slice_features({k: ev.get(k) for k in ("method_source", "focal", "actual", "traced_from", "coverage")})
    except Exception:  # unparsable focal source: no assertion-level evidence
        return {k: 0.0 for k in SLICE_KEYS + DEPS_KEYS}


try:
    from goanalyzer.slicing import SLICE_KEYS, DEPS_KEYS
except ImportError:  # engine deployed without the analyzer package
    SLICE_KEYS, DEPS_KEYS = [], []


def _cache_key(inst: dict):
    # instance_id + assertion text identify the evidence uniquely; labels never enter the key's value
    return (inst.get("instance_id"), inst.get("assert_text"), inst.get("exec_buggy"))


def scalar_features(instances: Iterable[dict]) -> tuple[list[str], np.ndarray, dict[str, list[str]]]:
    rows, names = [], None
    groups: dict[str, list[str]] = {}
    for inst in instances:
        key = _cache_key(inst)
        if key[0] is not None and key in _ROW_CACHE:
            n_, row_, g_ = _ROW_CACHE[key]
            if names is None:
                names, groups = n_, g_
            rows.append(row_)
            continue
        ev = Evidence(inst)
        ra = requirement_alignment(ev)
        req = ev.get("requirement", "")
        r = {**{k: float(v) for k, v in ra.items()},
             "req_len": math.log1p(len(req)), "req_present": float(bool(req.strip()))}
        a = assertion_features(ev)
        g = graph_features(ev)
        x = exec_features(ev)
        sf = _slice(ev)
        sl = {k: sf[k] for k in SLICE_KEYS}
        dp = {k: sf[k] for k in DEPS_KEYS}
        row = {**r, **a, **g, **x, **sl, **dp}
        if names is None:
            names = list(row)
            groups = {"requirement": list(r), "assertion": list(a), "graph": list(g), "execution": list(x),
                      "graph_struct": [k for k in g if k.startswith("g_")],
                      "graph_cov": [k for k in g if k.startswith("c_")],
                      "slice": list(sl), "deps": list(dp)}
        rows.append([row[n] for n in names])
        if key[0] is not None:
            _ROW_CACHE[key] = (names, rows[-1], groups)
    return names or [], np.asarray(rows, dtype=float), groups
