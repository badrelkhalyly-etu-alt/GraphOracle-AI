"""Lightweight assertion-level program slicing on the focal-method CFG.

Definitions (paper, Section IV-C):
  * post-dominance on G with a virtual sink joining EXIT and EXC_EXIT;
  * control dependence (Ferrante et al.): y is control dependent on x iff x has two successors
    s1, s2 such that y post-dominates s1 (or y = s1) and y does not strictly post-dominate x;
  * data dependence: reaching definitions of local variables and parameters (intra-procedural,
    fields and aliasing ignored);
  * assertion slice criterion: the RETURN nodes of the focal method executed by the test (all
    RETURN/THROW nodes when no coverage is available) - the value checked by the assertion
    is produced at one of them;
  * G_A = backward closure of the criterion over control and data dependences.
Limitations: intra-procedural only; callees, fields, arrays and aliasing are not tracked;
coverage is per test method, so oracles of the same test share the executed criterion.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field

from .cfg import CFG, build_cfg
from .parse import iter_methods, parse, text, walk

_JAVA_KW = {"true", "false", "null", "this", "super", "new", "return", "instanceof", "length"}


def _idents(node) -> set[str]:
    out = set()
    if node is None:
        return out
    for n in walk(node):
        if n.type == "identifier":
            p = n.parent
            # skip method names and field names after a dot
            if p is not None and p.type == "method_invocation" and p.child_by_field_name("name") == n:
                continue
            if p is not None and p.type == "field_access" and p.child_by_field_name("field") == n:
                continue
            t = text(n)
            if t not in _JAVA_KW:
                out.add(t)
    return out


def _defs(node) -> set[str]:
    out = set()
    if node is None:
        return out
    for n in walk(node):
        if n.type == "variable_declarator":
            out.add(text(n.child_by_field_name("name")))
        elif n.type == "assignment_expression":
            left = n.child_by_field_name("left")
            if left is not None and left.type == "identifier":
                out.add(text(left))
        elif n.type == "update_expression":
            for c in n.named_children:
                if c.type == "identifier":
                    out.add(text(c))
        elif n.type == "enhanced_for_statement":
            out.add(text(n.child_by_field_name("name")))
        elif n.type == "catch_formal_parameter":
            nm = n.child_by_field_name("name")
            if nm is not None:
                out.add(text(nm))
    return out


@dataclass
class Dependences:
    cfg: CFG
    params: list[str]
    cd: dict[int, set[int]] = field(default_factory=dict)   # y -> {x : y control-dependent on x}
    dd: dict[int, set[int]] = field(default_factory=dict)   # use node -> {def nodes}
    uses: dict[int, set[str]] = field(default_factory=dict)


def analyse(cfg: CFG, params: list[str]) -> Dependences:
    ids = [n.id for n in cfg.nodes]
    succ = {i: [] for i in ids}
    pred = {i: [] for i in ids}
    for e in cfg.edges:
        succ[e.src].append(e.dst)
        pred[e.dst].append(e.src)
    sink = -1
    exits = {cfg.exit, cfg.exc_exit}
    # ---- post-dominators (iterative, on reverse graph with a virtual sink)
    full = set(ids) | {sink}
    pdom = {i: set(full) for i in ids}
    pdom[sink] = {sink}
    rsucc = {i: (succ[i] + ([sink] if i in exits else [])) for i in ids}
    changed = True
    while changed:
        changed = False
        for i in ids:
            ss = rsucc[i]
            new = ({i} | set.intersection(*(pdom[s] for s in ss))) if ss else {i}
            if new != pdom[i]:
                pdom[i] = new
                changed = True
    cd = {i: set() for i in ids}
    for x in ids:
        if len(set(succ[x])) < 2:
            continue
        for s in set(succ[x]):
            for y in pdom.get(s, set()):
                if y == sink:
                    continue
                if y == x or y not in pdom[x]:
                    cd[y].add(x)
    # ---- def/use
    defs, uses = {}, {}
    for n in cfg.nodes:
        a = cfg.ast.get(n.id)
        stmt = cfg.ast.get(n.id)
        if n.kind == "LOOP" and stmt is not None and stmt.parent is not None and stmt.parent.type == "enhanced_for_statement":
            defs[n.id] = _defs(stmt.parent)
            uses[n.id] = _idents(stmt)
            continue
        if n.kind == "ENTRY":
            defs[n.id], uses[n.id] = set(params), set()
            continue
        d = _defs(a)
        u = _idents(a)
        # a plain `x = expr` does not use x
        if a is not None and a.type == "expression_statement" and a.named_children and a.named_children[0].type == "assignment_expression":
            asg = a.named_children[0]
            if text(asg).split("=")[0].strip() in d and not re.search(r"[+\-*/%&|^]=", text(asg)):
                u = _idents(asg.child_by_field_name("right"))
        defs[n.id], uses[n.id] = d, u
    # ---- reaching definitions
    IN = {i: set() for i in ids}
    OUT = {i: {(v, i) for v in defs[i]} for i in ids}
    order = sorted(ids)
    changed = True
    while changed:
        changed = False
        for i in order:
            inn = set().union(*(OUT[p] for p in pred[i])) if pred[i] else set()
            out = {(v, d) for (v, d) in inn if v not in defs[i]} | {(v, i) for v in defs[i]}
            if inn != IN[i] or out != OUT[i]:
                IN[i], OUT[i] = inn, out
                changed = True
    dd = {i: {d for (v, d) in IN[i] if v in uses[i]} for i in ids}
    return Dependences(cfg, params, cd, dd, uses)


def backward_slice(dep: Dependences, criterion: set[int], data: bool = True) -> set[int]:
    seen, stack = set(), list(criterion)
    while stack:
        n = stack.pop()
        if n in seen:
            continue
        seen.add(n)
        stack.extend(dep.cd.get(n, ()))
        if data:
            stack.extend(dep.dd.get(n, ()))
    return seen


def _params_of(method_node) -> list[str]:
    ps = method_node.child_by_field_name("parameters")
    out = []
    if ps is not None:
        for p in ps.named_children:
            nm = p.child_by_field_name("name")
            if nm is None:
                for c in p.named_children:
                    if c.type == "variable_declarator":
                        nm = c.child_by_field_name("name")
            if nm is not None:
                out.append(text(nm))
    return out


_BOUNDARY = re.compile(r'^(null|""|0|0L|-\d+L?|\'\'|new \w+\[0\]|Integer\.(MIN|MAX)_VALUE|Long\.(MIN|MAX)_VALUE)$')


def _call_args(actual: str, method: str) -> list[str] | None:
    i = actual.find(method + "(")
    if i < 0:
        return None
    j, depth, start, args, cur = i + len(method) + 1, 1, i + len(method) + 1, [], ""
    in_str = False
    while j < len(actual) and depth:
        ch = actual[j]
        if ch == '"' and actual[j - 1] != "\\":
            in_str = not in_str
        if not in_str:
            if ch in "([{":
                depth += 1
            elif ch in ")]}":
                depth -= 1
                if depth == 0:
                    break
            elif ch == "," and depth == 1:
                args.append(cur.strip())
                cur = ""
                j += 1
                continue
        cur += ch
        j += 1
    if cur.strip():
        args.append(cur.strip())
    return args


def slice_features(inst: dict) -> dict:
    """Assertion-level graph features (group 'slice') and dependence features (group 'deps')."""
    src = inst.get("method_source", "")
    focal = inst.get("focal", {})
    start = int(focal.get("start_line", 1))
    wrapped = "class X {\n" + src + "\n}"
    ms = list(iter_methods(parse(wrapped)))
    zero = {k: 0.0 for k in SLICE_KEYS + DEPS_KEYS}
    if not ms:
        return zero
    m = ms[0]
    cfg = build_cfg(m.node, m.signature)
    params = _params_of(m.node)
    dep = analyse(cfg, params)
    offset = start - 2  # wrapped line 2 == focal start_line
    cov = {int(k): v for k, v in (inst.get("coverage") or {}).items()}

    def covered(n):
        c = cov.get(n.start_line + offset)
        return c is not None and c[1] > 0

    def partial(n):
        c = cov.get(n.start_line + offset)
        return c is not None and c[1] > 0 and c[2] > 0

    stmt = [n for n in cfg.nodes if n.kind not in ("ENTRY", "EXIT", "EXC_EXIT")]
    preds_all = [n for n in stmt if n.kind in ("COND", "LOOP", "SWITCH")]
    outs = [n for n in stmt if n.kind in ("RETURN", "THROW")]
    outs_cov = [n for n in outs if covered(n)]
    crit = {n.id for n in (outs_cov or outs)}
    if not crit:  # void method: statements that write to parameters/fields are not tracked -> whole method
        crit = {n.id for n in stmt}
    sl = backward_slice(dep, crit) - {cfg.entry}
    sl_cd = backward_slice(dep, crit, data=False) - {cfg.entry}
    byid = {n.id: n for n in cfg.nodes}
    sl_nodes = [byid[i] for i in sl if i in byid and byid[i].kind not in ("EXIT", "EXC_EXIT")]
    sl_preds = [n for n in sl_nodes if n.kind in ("COND", "LOOP", "SWITCH")]
    lg = lambda x: math.log1p(max(0, x))  # noqa: E731
    depth = 0
    for o in outs_cov:
        depth = max(depth, len(backward_slice(dep, {o.id}, data=False) & {p.id for p in preds_all}))
    # parameters read by predicates of the slice, and boundary arguments flowing into them
    pred_uses = set().union(*(dep.uses.get(p.id, set()) for p in sl_preds)) if sl_preds else set()
    params_in_preds = [p for p in params if p in pred_uses]
    args = _call_args(inst.get("actual", "") or inst.get("traced_from", ""), focal.get("method", "")) or []
    boundary_hit, lit = 0.0, 0
    for k, a in enumerate(args):
        if re.match(r'^(-?\d|"|\'|null|true|false)', a):
            lit += 1
        if k < len(params) and _BOUNDARY.match(a) and params[k] in pred_uses:
            boundary_hit = 1.0
    dd_edges = sum(len(dep.dd.get(i, set()) & sl) for i in sl)
    cd_edges = sum(len(dep.cd.get(i, set()) & sl) for i in sl)
    n_stmt = max(1, len(stmt))
    return {
        "s_size": len(sl_nodes) / n_stmt,
        "s_cd_only_size": len([i for i in sl_cd if i in byid]) / n_stmt,
        "s_preds": lg(len(sl_preds)),
        "s_pred_ratio": len(sl_preds) / max(1, len(preds_all)),
        "s_cov": (sum(covered(n) for n in sl_nodes) / max(1, len(sl_nodes))) if cov else 0.0,
        "s_pred_partial": (sum(partial(n) for n in sl_preds) / max(1, len(sl_preds))) if cov else 0.0,
        "s_pred_uncovered": lg(sum(not covered(n) for n in sl_preds)) if cov else 0.0,
        "s_returns_cov": lg(len(outs_cov)),
        "s_cd_depth": lg(depth),
        "s_exc": float(any(n.kind in ("THROW", "CATCH") for n in sl_nodes)),
        "d_dd_edges": lg(dd_edges),
        "d_cd_edges": lg(cd_edges),
        "d_params_in_preds": len(params_in_preds) / max(1, len(params)),
        "d_boundary_arg_in_pred": boundary_hit,
        "d_literal_args": lit / max(1, len(args)) if args else 0.0,
        "d_args_resolved": float(bool(args)),
    }


SLICE_KEYS = ["s_size", "s_cd_only_size", "s_preds", "s_pred_ratio", "s_cov", "s_pred_partial", "s_pred_uncovered",
              "s_returns_cov", "s_cd_depth", "s_exc"]
DEPS_KEYS = ["d_dd_edges", "d_cd_edges", "d_params_in_preds", "d_boundary_arg_in_pred", "d_literal_args",
             "d_args_resolved"]
