"""Intra-procedural, statement-level Control Flow Graph for Java methods.

Definitions (docs/methodology/formalization.md §2):
  G = (N, E, n_entry, n_exit, n_exc)
  * N  : ENTRY, EXIT, EXC_EXIT (abnormal exit) and one node per *simple* statement
         or per *predicate* (if / loop / switch condition), plus CATCH and FINALLY
         region heads.
  * E  : directed, labelled edges
         SEQ (fall-through), TRUE/FALSE (two-way predicates), CASE/DEFAULT (switch),
         BACK (loop back-edge), BREAK, CONTINUE, RETURN, THROW (explicit throw),
         EXC (implicit exception from a statement that may raise, inside try or to
         EXC_EXIT for invocations/throws outside try).

Supported constructs: blocks, if/else, while, do-while, for, enhanced-for, switch
(classic groups and arrow rules), labelled break/continue, return, throw, try /
catch / finally, try-with-resources, synchronized, yield, local declarations and
expression statements.

Deliberate approximations (documented limitations):
  * short-circuit operators (&&, ||) and the ternary operator are NOT decomposed;
    they are counted as extra decision points in `decision_points` (McCabe) but do
    not create CFG nodes;
  * lambda bodies, anonymous and local classes are opaque (separate methods);
  * implicit exceptions are only modelled from statements that contain a method
    invocation, object creation, array access, cast or division, or an explicit
    throw; JVM errors are ignored;
  * a finally block is modelled once (not duplicated per exit path), so some paths
    through `finally` are over-approximated.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from typing import Optional

import tree_sitter as ts

from .parse import text, walk

SIMPLE = {
    "expression_statement", "local_variable_declaration", "empty_statement",
    "assert_statement", "explicit_constructor_invocation", "local_class_declaration",
    "class_declaration", "record_declaration", "enum_declaration", "interface_declaration",
}
MAY_THROW_TYPES = {"method_invocation", "object_creation_expression", "array_access",
                   "cast_expression", "throw_statement", "explicit_constructor_invocation"}
DECISION_OPS = {"&&", "||"}


@dataclass
class Node:
    id: int
    kind: str
    label: str
    start_line: int = 0
    end_line: int = 0
    stmt_type: str = ""


@dataclass
class Edge:
    src: int
    dst: int
    kind: str


@dataclass
class CFG:
    method: str
    nodes: list[Node] = field(default_factory=list)
    edges: list[Edge] = field(default_factory=list)
    entry: int = 0
    exit: int = 1
    exc_exit: int = 2
    decision_points: int = 0  # McCabe decision count incl. && || ?: catch, case
    unsupported: list[str] = field(default_factory=list)
    ast: dict = field(default_factory=dict, repr=False)  # node id -> tree-sitter node (not serialised)

    # ------------------------------------------------------------------ export
    def to_dict(self) -> dict:
        return {
            "method": self.method,
            "entry": self.entry, "exit": self.exit, "exc_exit": self.exc_exit,
            "nodes": [asdict(n) for n in self.nodes],
            "edges": [asdict(e) for e in self.edges],
            "metrics": self.metrics(),
            "unsupported": self.unsupported,
        }

    def to_json(self, **kw) -> str:
        return json.dumps(self.to_dict(), **kw)

    def to_graphml(self) -> str:
        from xml.sax.saxutils import escape
        out = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<graphml xmlns="http://graphml.graphdrawing.org/xmlns">',
               '<key id="kind" for="node" attr.name="kind" attr.type="string"/>',
               '<key id="label" for="node" attr.name="label" attr.type="string"/>',
               '<key id="line" for="node" attr.name="start_line" attr.type="int"/>',
               '<key id="ekind" for="edge" attr.name="kind" attr.type="string"/>',
               f'<graph id="{escape(self.method)}" edgedefault="directed">']
        for n in self.nodes:
            out.append(f'<node id="n{n.id}"><data key="kind">{n.kind}</data>'
                       f'<data key="label">{escape(n.label)}</data><data key="line">{n.start_line}</data></node>')
        for i, e in enumerate(self.edges):
            out.append(f'<edge id="e{i}" source="n{e.src}" target="n{e.dst}"><data key="ekind">{e.kind}</data></edge>')
        out += ["</graph>", "</graphml>"]
        return "\n".join(out)

    # ----------------------------------------------------------------- queries
    def succ(self, nid: int) -> list[Edge]:
        return [e for e in self.edges if e.src == nid]

    def reachable(self, start: Optional[int] = None) -> set[int]:
        start = self.entry if start is None else start
        seen, stack = set(), [start]
        while stack:
            n = stack.pop()
            if n in seen:
                continue
            seen.add(n)
            stack.extend(e.dst for e in self.succ(n))
        return seen

    def metrics(self) -> dict:
        reach = self.reachable()
        nodes = [n for n in self.nodes if n.id in reach]
        edges = [e for e in self.edges if e.src in reach and e.dst in reach]
        n_nodes, n_edges = len(nodes), len(edges)
        kinds = [n.kind for n in nodes]
        ekinds = [e.kind for e in edges]
        return {
            "n_nodes": n_nodes,
            "n_edges": n_edges,
            # McCabe on the graph: E - N + 2 (single connected component).
            "cyclomatic_graph": max(1, n_edges - n_nodes + 2),
            # McCabe by decision counting (includes && || ?: which the CFG does not split)
            "cyclomatic_decisions": 1 + self.decision_points,
            "n_predicates": kinds.count("COND") + kinds.count("LOOP") + kinds.count("SWITCH"),
            "n_loops": kinds.count("LOOP"),
            "n_returns": kinds.count("RETURN"),
            "n_throws": kinds.count("THROW"),
            "n_catch": kinds.count("CATCH"),
            "n_exc_edges": ekinds.count("EXC") + ekinds.count("THROW"),
            "n_back_edges": ekinds.count("BACK"),
            "max_nesting": self._max_nesting,
            "unreachable_nodes": len([n for n in self.nodes if n.id not in reach and n.kind not in ("EXC_EXIT",)]),
        }

    _max_nesting: int = 0


class _Builder:
    def __init__(self, method_node: ts.Node, name: str):
        self.cfg = CFG(method=name)
        self._new("ENTRY", "entry")
        self._new("EXIT", "exit")
        self._new("EXC_EXIT", "exceptional exit")
        self.loop_stack: list[tuple[Optional[str], int, list]] = []  # (label, continue_target, break_list)
        self.switch_breaks: list[list] = []
        self.try_stack: list[list[int]] = []  # catch heads (or finally head) per enclosing try
        self.pending_label: Optional[str] = None
        self.depth = 0
        self.method_node = method_node

    # ---------------------------------------------------------------- helpers
    def _new(self, kind: str, label: str, node: Optional[ts.Node] = None) -> int:
        nid = len(self.cfg.nodes)
        sl = node.start_point[0] + 1 if node is not None else 0
        el = node.end_point[0] + 1 if node is not None else 0
        lab = " ".join(label.split())
        if len(lab) > 90:
            lab = lab[:87] + "..."
        self.cfg.nodes.append(Node(nid, kind, lab, sl, el, node.type if node is not None else ""))
        if node is not None:
            self.cfg.ast[nid] = node
        return nid

    def _edge(self, src: int, dst: int, kind: str = "SEQ"):
        if not any(e.src == src and e.dst == dst and e.kind == kind for e in self.cfg.edges):
            self.cfg.edges.append(Edge(src, dst, kind))

    def _connect(self, dangling: list[tuple[int, str]], dst: int):
        for src, kind in dangling:
            self._edge(src, dst, kind)

    def _may_throw(self, node: ts.Node) -> bool:
        for n in walk(node):
            if n.type in ("lambda_expression", "class_body"):
                continue
            if n.type in MAY_THROW_TYPES:
                return True
            if n.type == "binary_expression" and any(text(c) in ("/", "%") for c in n.children):
                return True
        return False

    def _exc_edge(self, nid: int):
        if self.try_stack:
            for h in self.try_stack[-1]:
                self._edge(nid, h, "EXC")
        else:
            self._edge(nid, self.cfg.exc_exit, "EXC")

    def _count_decisions(self, node: ts.Node):
        for n in walk(node):
            if n.type in ("lambda_expression", "class_body") and n is not node:
                continue
            if n.type == "binary_expression":
                op = next((c for c in n.children if not c.is_named), None)
                if op is not None and text(op) in DECISION_OPS:
                    self.cfg.decision_points += 1
            elif n.type == "ternary_expression":
                self.cfg.decision_points += 1

    # --------------------------------------------------------------- building
    def build(self) -> CFG:
        body = self.method_node.child_by_field_name("body")
        if body is None:  # abstract / interface method
            self._edge(self.cfg.entry, self.cfg.exit)
            return self.cfg
        out = self.stmt(body, [(self.cfg.entry, "SEQ")])
        self._connect(out, self.cfg.exit)
        return self.cfg

    def stmts(self, nodes: list[ts.Node], preds):
        for s in nodes:
            if not s.is_named or s.type in ("line_comment", "block_comment"):
                continue
            preds = self.stmt(s, preds)
        return preds

    def stmt(self, s: ts.Node, preds):
        t = s.type
        self.depth += 1
        self.cfg._max_nesting = max(self.cfg._max_nesting, self.depth)
        try:
            meth = getattr(self, "s_" + t, None)
            if meth is not None:
                return meth(s, preds)
            if t in SIMPLE or t.endswith("_statement") or t.endswith("_declaration"):
                if t not in SIMPLE:
                    self.cfg.unsupported.append(t)
                self._count_decisions(s)
                nid = self._new("STMT", text(s), s)
                self._connect(preds, nid)
                if self._may_throw(s):
                    self._exc_edge(nid)
                return [(nid, "SEQ")]
            self.cfg.unsupported.append(t)
            return preds
        finally:
            self.depth -= 1

    def s_block(self, s, preds):
        return self.stmts(s.named_children, preds)

    s_constructor_body = s_block

    def s_labeled_statement(self, s, preds):
        label = text(s.named_children[0])
        self.pending_label = label
        inner = s.named_children[-1]
        out = self.stmt(inner, preds)
        self.pending_label = None
        return out

    def s_if_statement(self, s, preds):
        cond = s.child_by_field_name("condition")
        self._count_decisions(cond)
        self.cfg.decision_points += 1
        c = self._new("COND", "if " + text(cond), s)
        self.cfg.ast[c] = cond
        self._connect(preds, c)
        if self._may_throw(cond):
            self._exc_edge(c)
        out = self.stmt(s.child_by_field_name("consequence"), [(c, "TRUE")])
        alt = s.child_by_field_name("alternative")
        if alt is not None:
            out = out + self.stmt(alt, [(c, "FALSE")])
        else:
            out = out + [(c, "FALSE")]
        return out

    def _loop(self, s, preds, head_label, cond_node, body, update=None, kind="while"):
        label, self.pending_label = self.pending_label, None
        if cond_node is not None:
            self._count_decisions(cond_node)
        self.cfg.decision_points += 1
        head = self._new("LOOP", head_label, s)
        self.cfg.ast[head] = cond_node if cond_node is not None else None
        self._connect(preds, head)
        if cond_node is not None and self._may_throw(cond_node):
            self._exc_edge(head)
        breaks: list = []
        cont_target = head
        upd_id = None
        if update:
            upd_id = self._new("STMT", "update: " + ", ".join(text(u) for u in update), update[0])
            self._edge(upd_id, head, "BACK")
            cont_target = upd_id
        self.loop_stack.append((label, cont_target, breaks))
        body_out = self.stmt(body, [(head, "TRUE")])
        self.loop_stack.pop()
        if upd_id is not None:
            self._connect(body_out, upd_id)
        else:
            for src, _k in body_out:
                self._edge(src, head, "BACK")
        exits = [(head, "FALSE")] if not (cond_node is None and kind == "for") else []
        return exits + breaks

    def s_while_statement(self, s, preds):
        cond = s.child_by_field_name("condition")
        return self._loop(s, preds, "while " + text(cond), cond, s.child_by_field_name("body"))

    def s_for_statement(self, s, preds):
        inits = s.children_by_field_name("init")
        for i in inits:
            nid = self._new("STMT", "init: " + text(i), i)
            self._connect(preds, nid)
            if self._may_throw(i):
                self._exc_edge(nid)
            preds = [(nid, "SEQ")]
        cond = s.child_by_field_name("condition")
        updates = s.children_by_field_name("update")
        return self._loop(s, preds, "for (" + (text(cond) if cond else "") + ")", cond,
                          s.child_by_field_name("body"), update=updates or None, kind="for")

    def s_enhanced_for_statement(self, s, preds):
        val = s.child_by_field_name("value")
        name = s.child_by_field_name("name")
        out = self._loop(s, preds, f"for ({text(name)} : {text(val)})", val, s.child_by_field_name("body"))
        # iterating may throw (NPE, ConcurrentModification) -> model from head
        return out

    def s_do_statement(self, s, preds):
        label, self.pending_label = self.pending_label, None
        cond = s.child_by_field_name("condition")
        self._count_decisions(cond)
        self.cfg.decision_points += 1
        breaks: list = []
        # placeholder condition node created first so `continue` can target it
        c = self._new("LOOP", "do-while " + text(cond), s)
        self.cfg.ast[c] = cond
        self.loop_stack.append((label, c, breaks))
        start_idx = len(self.cfg.nodes)
        body_out = self.stmt(s.child_by_field_name("body"), preds)
        self.loop_stack.pop()
        self._connect(body_out, c)
        first_body = start_idx if start_idx < len(self.cfg.nodes) else c
        self._edge(c, first_body, "BACK")
        return [(c, "FALSE")] + breaks

    def s_switch_expression(self, s, preds):
        cond = s.child_by_field_name("condition")
        sw = self._new("SWITCH", "switch " + text(cond), s)
        self.cfg.ast[sw] = cond
        self._connect(preds, sw)
        body = s.child_by_field_name("body")
        breaks: list = []
        self.switch_breaks.append(breaks)
        label, self.pending_label = self.pending_label, None
        self.loop_stack.append((label, -1, breaks))  # break target only
        out: list = []
        fall: list = []
        has_default = False
        for grp in body.named_children:
            if grp.type not in ("switch_block_statement_group", "switch_rule"):
                continue
            labels = [c for c in grp.named_children if c.type == "switch_label"]
            is_default = any(text(l).startswith("default") for l in labels)
            has_default |= is_default
            self.cfg.decision_points += sum(1 for l in labels if not text(l).startswith("default"))
            kind = "DEFAULT" if is_default else "CASE"
            entry = [(sw, kind)] + (fall if grp.type == "switch_block_statement_group" else [])
            stm = [c for c in grp.named_children if c.type != "switch_label"]
            res = self.stmts(stm, entry)
            if grp.type == "switch_rule":
                out += res
                fall = []
            else:
                fall = res
        out += fall
        if not has_default:
            out.append((sw, "DEFAULT"))
        self.loop_stack.pop()
        self.switch_breaks.pop()
        return out + breaks

    s_switch_statement = s_switch_expression

    def s_break_statement(self, s, preds):
        nid = self._new("STMT", text(s), s)
        self._connect(preds, nid)
        lab = s.named_children[0] if s.named_children else None
        target = None
        for (l, _c, brk) in reversed(self.loop_stack):
            if lab is None or (l is not None and text(lab) == l):
                target = brk
                break
        if target is not None:
            target.append((nid, "BREAK"))
        return []

    def s_continue_statement(self, s, preds):
        nid = self._new("STMT", text(s), s)
        self._connect(preds, nid)
        lab = s.named_children[0] if s.named_children else None
        for (l, c, _b) in reversed(self.loop_stack):
            if c == -1:
                continue
            if lab is None or (l is not None and text(lab) == l):
                self._edge(nid, c, "CONTINUE")
                break
        return []

    def s_return_statement(self, s, preds):
        self._count_decisions(s)
        nid = self._new("RETURN", text(s), s)
        self._connect(preds, nid)
        if self._may_throw(s):
            self._exc_edge(nid)
        self._edge(nid, self.cfg.exit, "RETURN")
        return []

    def s_yield_statement(self, s, preds):
        self._count_decisions(s)
        nid = self._new("STMT", text(s), s)
        self._connect(preds, nid)
        return [(nid, "SEQ")]

    def s_throw_statement(self, s, preds):
        nid = self._new("THROW", text(s), s)
        self._connect(preds, nid)
        if self.try_stack:
            for h in self.try_stack[-1]:
                self._edge(nid, h, "THROW")
        else:
            self._edge(nid, self.cfg.exc_exit, "THROW")
        return []

    def s_synchronized_statement(self, s, preds):
        body = next(c for c in s.named_children if c.type == "block")
        return self.stmt(body, preds)

    def _try(self, s, preds, resources=None):
        catches = [c for c in s.named_children if c.type == "catch_clause"]
        fin = next((c for c in s.named_children if c.type == "finally_clause"), None)
        heads = []
        for c in catches:
            self.cfg.decision_points += 1
            param = next((x for x in c.named_children if x.type == "catch_formal_parameter"), None)
            heads.append(self._new("CATCH", "catch " + text(param), c))
        fin_head = self._new("FINALLY", "finally", fin) if fin is not None else None
        handler_targets = heads + ([fin_head] if fin_head is not None else [])
        self.try_stack.append(handler_targets)
        if resources is not None:
            nid = self._new("STMT", "resources " + text(resources), resources)
            self._connect(preds, nid)
            self._exc_edge(nid)
            preds = [(nid, "SEQ")]
        body_out = self.stmt(s.child_by_field_name("body"), preds)
        self.try_stack.pop()
        out = list(body_out)
        for c, h in zip(catches, heads):
            cbody = c.child_by_field_name("body")
            out += self.stmt(cbody, [(h, "SEQ")])
        if fin_head is not None:
            self._connect(out, fin_head)
            fbody = fin.named_children[-1]
            fout = self.stmt(fbody, [(fin_head, "SEQ")])
            # finally may propagate the pending exception
            for src, _k in fout:
                self._edge(src, self.cfg.exc_exit if not self.try_stack else self.try_stack[-1][0], "EXC")
            return fout
        return out

    def s_try_statement(self, s, preds):
        return self._try(s, preds)

    def s_try_with_resources_statement(self, s, preds):
        res = s.child_by_field_name("resources")
        return self._try(s, preds, resources=res)


def build_cfg(method_node: ts.Node, name: str = "") -> CFG:
    if not name:
        n = method_node.child_by_field_name("name")
        name = text(n) if n is not None else "<method>"
    return _Builder(method_node, name).build()


def cfg_from_source(source: str, method_name: str, class_name: Optional[str] = None) -> CFG:
    from .parse import find_methods
    ms = find_methods(source, method_name, class_name)
    if not ms:
        raise KeyError(f"method {method_name} not found")
    m = ms[0]
    return build_cfg(m.node, m.signature)


def nodes_on_lines(cfg: CFG, lines: set[int]) -> set[int]:
    return {n.id for n in cfg.nodes if n.start_line in lines}


def bounded_paths(cfg: CFG, max_paths: int = 200, max_visits: int = 2) -> list[list[int]]:
    """Enumerate entry->exit paths, visiting each node at most `max_visits` times
    (loop bound k=1 unrolling by default). Exploration stops after `max_paths`."""
    paths: list[list[int]] = []
    adj: dict[int, list[int]] = {}
    for e in cfg.edges:
        adj.setdefault(e.src, []).append(e.dst)

    def dfs(n, path, visits):
        if len(paths) >= max_paths:
            return
        if n in (cfg.exit, cfg.exc_exit):
            paths.append(path + [n])
            return
        for d in adj.get(n, []):
            if visits.get(d, 0) < max_visits:
                visits[d] = visits.get(d, 0) + 1
                dfs(d, path + [n], visits)
                visits[d] -= 1

    dfs(cfg.entry, [], {cfg.entry: 1})
    return paths
