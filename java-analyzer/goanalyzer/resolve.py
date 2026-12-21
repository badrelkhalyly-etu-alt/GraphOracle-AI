"""Type-aware focal-method resolution (campaign S3, Priority 4).

The v1 resolver (experiments/build_dataset.SourceIndex.resolve) only handles static receivers (``Type.m()``) and the
test-name convention. This resolver is used as a *fallback* when v1 fails, so every oracle resolved by v1 keeps the
same focal method. It infers the receiver type of each call in the asserted expression from:
  * declared local variable types in the test method (before the assertion), method parameters, test-class fields;
  * object creation (``new T(...)``), casts, and the declared return type of an already-resolved call
    (return-type inference along call chains, e.g. ``parser.parse(o, a).getOptionValue("x")``);
  * static receivers and import statements (to disambiguate classes sharing a simple name);
  * superclasses declared in the indexed source (method lookup walks ``extends``);
  * overload resolution by arity, then by literal argument kinds (string / char / numeric / boolean / null).
Limitations: no generics substitution, no interface default methods, no lambdas, no JDK types (JDK calls are not focal).
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Optional

from .parse import parse, text, walk, iter_methods

_GEN = re.compile(r"<.*>")


def _simple(t: str) -> str:
    t = _GEN.sub("", t or "").replace("[]", "").replace("...", "").strip()
    return t.split(".")[-1]


def _arity(params: str) -> int:
    inner = params.strip()[1:-1].strip()
    if not inner:
        return 0
    depth, n = 0, 1
    for ch in inner:
        if ch == "<":
            depth += 1
        elif ch == ">":
            depth -= 1
        elif ch == "," and depth == 0:
            n += 1
    return n


def _lit_kind(node) -> Optional[str]:
    t = node.type
    if t == "string_literal":
        return "String"
    if t == "character_literal":
        return "char"
    if t in ("decimal_integer_literal", "hex_integer_literal", "octal_integer_literal", "binary_integer_literal",
             "decimal_floating_point_literal"):
        return "num"
    if t in ("true", "false"):
        return "boolean"
    if t == "null_literal":
        return "null"
    return None


def _param_types(params: str) -> list[str]:
    inner = params.strip()[1:-1]
    out, depth, cur = [], 0, ""
    for ch in inner:
        if ch == "<":
            depth += 1
        elif ch == ">":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur)
    types = []
    for p in out:
        p = re.sub(r"@\w+(\([^)]*\))?", "", p).replace("final ", "").strip()
        types.append(_simple(p.rsplit(" ", 1)[0]) if " " in p else _simple(p))
    return types


class TypeAwareResolver:
    def __init__(self, index):
        self.index = index            # build_dataset.SourceIndex over the implementation under test
        self._super: dict[str, Optional[str]] = {}

    # ------------------------------------------------------------------ class model
    def _class_paths(self, simple: str, imports: set[str]):
        paths = self.index.by_simple.get(simple, [])
        if len(paths) > 1 and imports:
            pref = [p for p in paths if any(str(p).replace("/", ".").endswith(i.replace(".", ".") + ".java")
                                            or str(p).endswith(i.replace(".", "/") + ".java") for i in imports)]
            if pref:
                return pref
        return paths

    def _superclass(self, path: Path) -> Optional[str]:
        k = str(path)
        if k not in self._super:
            src, _ = self.index.methods(path)
            m = re.search(r"\bclass\s+" + re.escape(path.stem) + r"\b[^{]*?\bextends\s+([\w.]+)", src)
            self._super[k] = _simple(m.group(1)) if m else None
        return self._super[k]

    def _methods_of(self, simple: str, name: str, imports: set[str], depth=0):
        """(path, MethodInfo) candidates named `name` declared by class `simple` or its superclasses."""
        out = []
        for p in self._class_paths(simple, imports):
            _, ms = self.index.methods(p)
            want = p.stem if name == "<init>" else name
            out += [(p, m) for m in ms if m.name == want and m.class_name.split(".")[0] == p.stem]
            if not out and depth < 6:
                sup = self._superclass(p)
                if sup and sup != simple:
                    out += self._methods_of(sup, name, imports, depth + 1)
        return out

    @staticmethod
    def _pick(cands, args):
        if not cands:
            return None
        ar = [c for c in cands if _arity(c[1].params) == len(args)]
        cands = ar or cands
        if len(cands) > 1:
            kinds = [_lit_kind(a) for a in args]
            def score(c):
                pts = _param_types(c[1].params)
                s = 0
                for k, t in zip(kinds, pts):
                    if k is None:
                        continue
                    if (k == "String" and t in ("String", "CharSequence", "Object")) or \
                       (k == "num" and t in ("int", "long", "double", "float", "short", "byte", "Number", "Integer",
                                             "Long", "Double")) or \
                       (k == "char" and t in ("char", "Character")) or (k == "boolean" and t in ("boolean", "Boolean")) or \
                       (k == "null" and t not in ("int", "long", "double", "float", "char", "boolean", "short", "byte")):
                        s += 1
                return s
            cands = sorted(cands, key=score, reverse=True)
        return cands[0]

    # ------------------------------------------------------------------ test-side type environment
    @staticmethod
    def _env(test_src: str, method_node, before_byte: int) -> dict[str, str]:
        env = {}
        tree = parse(test_src)
        for n in walk(tree.root_node):          # test-class fields
            if n.type == "field_declaration":
                t = n.child_by_field_name("type")
                for d in n.named_children:
                    if d.type == "variable_declarator" and t is not None:
                        env[text(d.child_by_field_name("name"))] = _simple(text(t))
        if method_node is not None:
            ps = method_node.child_by_field_name("parameters")
            for p in (ps.named_children if ps is not None else []):
                t, nm = p.child_by_field_name("type"), p.child_by_field_name("name")
                if t is not None and nm is not None:
                    env[text(nm)] = _simple(text(t))
            for n in walk(method_node):
                if n.type == "local_variable_declaration" and n.start_byte < before_byte:
                    t = n.child_by_field_name("type")
                    for d in n.named_children:
                        if d.type == "variable_declarator" and t is not None:
                            ty = text(t)
                            if ty == "var":
                                v = d.child_by_field_name("value")
                                if v is not None and v.type == "object_creation_expression":
                                    ty = text(v.child_by_field_name("type"))
                            env[text(d.child_by_field_name("name"))] = _simple(ty)
        return env

    @staticmethod
    def _imports(test_src: str) -> set[str]:
        return set(re.findall(r"^import\s+(?:static\s+)?([\w.]+)\s*;", test_src, re.M))

    # ------------------------------------------------------------------ expression typing
    def _type_of(self, node, env, imports, depth=0):
        if node is None or depth > 8:
            return None, None
        t = node.type
        if t == "identifier":
            nm = text(node)
            if nm in env:
                return env[nm], None
            if nm[:1].isupper() and nm in self.index.by_simple:   # static receiver
                return nm, None
            return None, None
        if t == "object_creation_expression":
            return _simple(text(node.child_by_field_name("type"))), None
        if t == "cast_expression":
            return _simple(text(node.child_by_field_name("type"))), None
        if t == "parenthesized_expression" and node.named_children:
            return self._type_of(node.named_children[0], env, imports, depth + 1)
        if t == "method_invocation":
            res = self._resolve_call(node, env, imports, depth + 1)
            if res is None:
                return None, None
            path, m = res
            rt = m.node.child_by_field_name("type")
            return (_simple(text(rt)) if rt is not None else None), res
        return None, None

    def _resolve_call(self, call, env, imports, depth=0):
        name = text(call.child_by_field_name("name"))
        args = list(call.child_by_field_name("arguments").named_children)
        obj = call.child_by_field_name("object")
        if obj is None:
            return None  # unqualified call: helper of the test class or inherited test utility
        recv_type, _ = self._type_of(obj, env, imports, depth)
        if not recv_type:
            return None
        return self._pick(self._methods_of(recv_type, name, imports), args)

    # ------------------------------------------------------------------ public API
    def resolve(self, actual: str, test_src: str, test_method: str, stmt_start: int):
        """Return (path, MethodInfo, how) for the outermost resolvable call of `actual`, or (None, None, reason)."""
        if not actual:
            return None, None, "no actual expression"
        tree = parse(test_src)
        mnode = next((m.node for m in iter_methods(tree) if m.name == test_method), None)
        env = self._env(test_src, mnode, stmt_start)
        imports = self._imports(test_src)
        wrapper = "class __W { void __f() { Object __x = " + actual + "; } }"
        wt = parse(wrapper)
        calls = [n for n in walk(wt.root_node) if n.type in ("method_invocation", "object_creation_expression")]
        for c in calls:  # walk order = outermost first
            if c.type == "object_creation_expression":
                ty = _simple(text(c.child_by_field_name("type")))
                args = list(c.child_by_field_name("arguments").named_children) if c.child_by_field_name("arguments") else []
                res = self._pick(self._methods_of(ty, "<init>", imports), args)
            else:
                res = self._resolve_call(c, env, imports)
            if res is not None:
                return res[0], res[1], "type-aware"
        return None, None, "unresolved (type-aware)"
