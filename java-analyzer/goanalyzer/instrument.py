"""Assertion extraction, soft-assertion instrumentation and candidate-oracle variants.

The instrumenter rewrites each assertion statement of the selected test methods into an
independently evaluated, non-throwing block (see runtime/org/graphoracle/GORec.java).
Candidate oracle variants are inserted *after* the original statement so that every
variant is evaluated in exactly the same program state.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field, asdict
from typing import Optional

from .parse import parse, text, walk, iter_methods

ASSERT_NAMES = {
    "assertEquals", "assertNotEquals", "assertTrue", "assertFalse", "assertNull",
    "assertNotNull", "assertSame", "assertNotSame", "assertArrayEquals",
}
# receivers whose invocation in the actual expression indicates side effects
SIDE_EFFECT_PREFIXES = ("next", "add", "remove", "put", "append", "set", "clear", "push", "pop",
                        "read", "write", "delete", "insert", "reset", "increment", "decrement",
                        "poll", "offer", "close", "start", "stop")


@dataclass
class Assertion:
    id: str
    test_class: str
    test_method: str
    line: int
    kind: str  # assertEquals, assertTrue, ...
    text: str
    message: str = ""
    expected: str = ""  # source text of the expected argument ('' for unary assertions)
    actual: str = ""    # source text of the actual / condition argument
    delta: str = ""
    invocations: list[str] = field(default_factory=list)  # method names called in actual
    qualified_calls: list[str] = field(default_factory=list)  # Receiver.method pairs
    traced_from: str = ""  # local variable traced back to its definition
    side_effect_risk: bool = False
    stmt_start: int = 0
    stmt_end: int = 0
    qualifier: str = ""    # e.g. "Assert." when the developer wrote Assert.assertEquals(...)
    variant: str = "dev"   # dev | obs | swap | flip | off1
    parent: str = ""       # id of the developer assertion a variant derives from

    def to_dict(self):
        return asdict(self)


def _split_args(kind: str, args: list[str]):
    msg = exp = act = delta = ""
    n = len(args)
    looks_msg = n > 0 and (args[0].lstrip().startswith('"') or re.match(r"(msg|message)\b", args[0].strip()) is not None)
    if kind in ("assertTrue", "assertFalse", "assertNull", "assertNotNull"):
        if n == 2:
            msg, act = args
        elif n == 1:
            act = args[0]
    else:  # binary assertions
        if n == 2:
            exp, act = args
        elif n == 3:
            if looks_msg and not re.fullmatch(r"[-+]?[0-9.eEfFdD]+", args[2].strip()):
                msg, exp, act = args
            elif looks_msg:
                # ambiguous: (msg, exp, act) where act numeric literal is unusual -> still msg form
                msg, exp, act = args
            else:
                exp, act, delta = args
        elif n == 4:
            msg, exp, act, delta = args
    return msg, exp, act, delta


def _calls(node) -> tuple[list[str], list[str]]:
    names, qual = [], []
    for n in walk(node):
        if n.type == "method_invocation":
            nm = text(n.child_by_field_name("name"))
            obj = n.child_by_field_name("object")
            names.append(nm)
            argc = len(n.child_by_field_name("arguments").named_children)
            qual.append((text(obj).split(".")[-1] if obj is not None else "") + "." + nm + "/" + str(argc))
        elif n.type == "object_creation_expression":
            t = n.child_by_field_name("type")
            names.append("<init>")
            args = n.child_by_field_name("arguments")
            qual.append(text(t) + ".<init>/" + str(len(args.named_children) if args is not None else 0))
    return names, qual


def _trace_identifier(method_node, ident: str, before_byte: int):
    """Find the last declaration/assignment of `ident` before the assertion; return its RHS node."""
    best = None
    for n in walk(method_node):
        if n.end_byte > before_byte:
            continue
        if n.type == "variable_declarator" and text(n.child_by_field_name("name")) == ident:
            v = n.child_by_field_name("value")
            if v is not None:
                best = v
        elif n.type == "assignment_expression" and text(n.child_by_field_name("left")) == ident:
            best = n.child_by_field_name("right")
    return best


def extract_assertions(source: str, class_fqn: str, methods: Optional[set[str]] = None) -> list[Assertion]:
    tree = parse(source)
    out: list[Assertion] = []
    for m in iter_methods(tree):
        if methods is not None and m.name not in methods:
            continue
        if "." in m.class_name:  # skip nested classes' methods
            continue
        idx = 0
        for n in walk(m.node):
            if n.type != "expression_statement":
                continue
            call = n.named_children[0] if n.named_children else None
            if call is None or call.type != "method_invocation":
                continue
            name = text(call.child_by_field_name("name"))
            if name not in ASSERT_NAMES:
                continue
            obj = call.child_by_field_name("object")
            if obj is not None and text(obj) not in ("Assert", "org.junit.Assert", "TestCase", "junit.framework.Assert", "this", "super"):
                continue
            # skip assertions inside lambdas / anonymous classes
            p, inside = n.parent, False
            while p is not None and p != m.node:
                if p.type in ("lambda_expression", "class_body"):
                    inside = True
                    break
                p = p.parent
            if inside:
                continue
            args = [text(a) for a in call.child_by_field_name("arguments").named_children]
            msg, exp, act, delta = _split_args(name, args)
            act_node = None
            for a in call.child_by_field_name("arguments").named_children:
                if text(a) == act:
                    act_node = a
            names, qual = _calls(act_node) if act_node is not None else ([], [])
            traced = ""
            if act_node is not None and not names and act_node.type == "identifier":
                rhs = _trace_identifier(m.node, text(act_node), n.start_byte)
                if rhs is not None:
                    names, qual = _calls(rhs)
                    traced = text(rhs)
            idx += 1
            aid = f"{m.name}@{idx}"
            risk = any(x.startswith(SIDE_EFFECT_PREFIXES) for x in names if x != "<init>")
            out.append(Assertion(
                id=aid, test_class=class_fqn, test_method=m.name, line=n.start_point[0] + 1,
                kind=name, text=text(n), message=msg, expected=exp, actual=act, delta=delta,
                invocations=names, qualified_calls=qual, traced_from=traced,
                side_effect_risk=risk, stmt_start=n.start_byte, stmt_end=n.end_byte,
                qualifier=(text(obj) + ".") if obj is not None else "",
            ))
    return out


# ---------------------------------------------------------------- variants
_STR = re.compile(r'^"(\\.|[^"\\])*"$')
_CHR = re.compile(r"^'(\\.|[^'\\])+'$")
_INT = re.compile(r"^-?(0|[1-9][0-9_]*)[lL]?$")
_FLT = re.compile(r"^-?[0-9]+\.[0-9]*([eE][-+]?[0-9]+)?[fFdD]?$|^-?[0-9]+[fFdD]$")


def literal_kind(expr: str) -> Optional[str]:
    e = expr.strip()
    if _STR.match(e):
        return "str"
    if _CHR.match(e):
        return "char"
    if e in ("true", "false", "Boolean.TRUE", "Boolean.FALSE"):
        return "bool"
    if e == "null":
        return "null"
    if _INT.match(e):
        return "int"
    if _FLT.match(e):
        return "float"
    return None


def java_string_literal(s: str) -> str:
    out = ['"']
    for c in s:
        if c == '"':
            out.append('\\"')
        elif c == "\\":
            out.append("\\\\")
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif ord(c) < 0x20 or ord(c) > 0x7e:
            out.append("\\u%04x" % ord(c))
        else:
            out.append(c)
    out.append('"')
    return "".join(out)


def _rebuild(a: Assertion, kind: str, expected: Optional[str]) -> str:
    parts = []
    if a.message:
        parts.append(a.message)
    if expected is not None and kind not in ("assertTrue", "assertFalse", "assertNull", "assertNotNull"):
        parts.append(expected)
    parts.append(a.actual)
    if a.delta:
        parts.append(a.delta)
    # a renamed assertion (flip / obs of unary oracles) may not be statically imported:
    # qualify it; same-name variants keep the original (unqualified) overload resolution
    callee = a.qualifier + kind if kind == a.kind else f"org.junit.Assert.{kind}"
    return f"{callee}({', '.join(parts)});"


def observed_literal(a: Assertion, observed: str) -> Optional[str]:
    """Turn the value observed on the implementation under test into a literal of the
    same kind as the developer's expected value (implementation-derived oracle)."""
    k = literal_kind(a.expected)
    if observed.startswith("S:"):
        v = observed[2:]
        if k == "str":
            return java_string_literal(v)
        return None
    if not observed.startswith("V:"):
        return None
    v = observed[2:]
    if k == "str" and v != "null":
        return java_string_literal(v)
    if k == "null" or v == "null":
        return "null" if k in ("str", "null") else None
    if k == "char" and len(v) == 1:
        return java_string_literal(v).replace('"', "'") if v != "'" else "'\\''"
    if k == "int" and re.fullmatch(r"-?[0-9]+", v):
        return v + ("L" if a.expected.strip().lower().endswith("l") else "")
    if k == "float" and re.fullmatch(r"-?[0-9.]+(E-?[0-9]+)?|NaN|-?Infinity", v):
        if v in ("NaN", "Infinity", "-Infinity"):
            return None
        return v + ("f" if a.expected.strip().lower().endswith("f") else "")
    if k == "bool" and v in ("true", "false"):
        return v
    return None


def make_variants(dev: list[Assertion], observed: dict[str, tuple[str, str]], rng) -> list[tuple[Assertion, str]]:
    """Return (variant, java_statement) pairs.

    obs  : implementation-derived oracle - the expected value is replaced by the value
           observed on the implementation under test (only where the developer oracle
           failed there, otherwise it duplicates the developer oracle);
    flip : polarity inversion for unary oracles (assertTrue<->assertFalse, Null<->NotNull);
    swap : plausible wrong value - expected replaced by another same-kind literal used as
           an expected value elsewhere in the same test class (no lexical fingerprint);
    off1 : off-by-one for integer expected values.
    """
    out = []
    by_kind: dict[str, list[str]] = {}
    for a in dev:
        k = literal_kind(a.expected) if a.expected else None
        if k in ("str", "int", "char", "float"):
            by_kind.setdefault(k, []).append(a.expected.strip())
    for a in dev:
        if a.side_effect_risk:
            continue
        outcome, obs_val = observed.get(a.id, ("", ""))
        cand: list[tuple[str, str, Optional[str]]] = []
        if a.kind in ("assertTrue", "assertFalse"):
            other = "assertFalse" if a.kind == "assertTrue" else "assertTrue"
            cand.append(("obs" if outcome == "F" else "flip", other, None))
        elif a.kind in ("assertNull", "assertNotNull"):
            other = "assertNotNull" if a.kind == "assertNull" else "assertNull"
            cand.append(("obs" if outcome == "F" else "flip", other, None))
        elif a.kind == "assertEquals" and a.expected:
            if outcome == "F":
                lit = observed_literal(a, obs_val)
                if lit is not None and lit != a.expected.strip():
                    cand.append(("obs", "assertEquals", lit))
            k = literal_kind(a.expected)
            pool = [x for x in by_kind.get(k, []) if x != a.expected.strip()] if k else []
            if pool:
                cand.append(("swap", "assertEquals", rng.choice(sorted(set(pool)))))
            elif k == "int":
                v = int(a.expected.strip().rstrip("lL").replace("_", ""))
                suf = "L" if a.expected.strip().lower().endswith("l") else ""
                cand.append(("off1", "assertEquals", f"{v + rng.choice([-1, 1])}{suf}"))
        for vk, kind, exp in cand:
            stmt = _rebuild(a, kind, exp)
            vid = f"{a.id}#{vk}"
            v = Assertion(**{**a.to_dict(), "id": vid, "kind": kind, "text": stmt,
                             "expected": exp if exp is not None else "", "variant": vk, "parent": a.id})
            out.append((v, stmt))
    return out


def instrument(source: str, dev: list[Assertion], variants: list[tuple[Assertion, str]] = ()) -> str:
    """Rewrite assertion statements into recorded soft assertions (+ inserted variants)."""
    src = source.encode("utf-8")
    by_parent: dict[str, list[tuple[Assertion, str]]] = {}
    for v, stmt in variants:
        by_parent.setdefault(v.parent, []).append((v, stmt))

    def wrap(aid: str, stmt: str) -> str:
        return (f'{{ org.graphoracle.GORec.begin("{aid}"); try {{ {stmt} org.graphoracle.GORec.ok(); }} '
                f'catch (Throwable __go_t) {{ org.graphoracle.GORec.ko(__go_t); }} }}')

    edits = []
    for a in dev:
        orig = src[a.stmt_start:a.stmt_end].decode("utf-8")
        rep = "{ " + wrap(a.id, orig) + " " + " ".join(wrap(v.id, s) for v, s in by_parent.get(a.id, [])) + " }"
        edits.append((a.stmt_start, a.stmt_end, rep.encode("utf-8")))
    for s, e, r in sorted(edits, reverse=True):
        src = src[:s] + r + src[e:]
    return src.decode("utf-8")


def stable_id(*parts: str) -> str:
    return hashlib.sha1("|".join(parts).encode()).hexdigest()[:12]
