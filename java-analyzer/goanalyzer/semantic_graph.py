"""Semantic Oracle Evidence Graph (SOEG) — campaign S3, Priority 1.

An assertion-sensitive extension of the Test Evidence Graph. Nodes: requirement constraints (Javadoc @return /
@throws clauses, null-handling sentences, code examples, documented literals), the assertion (kind, polarity), its
expected value, its actual expression (focal call and argument literals), the focal method's return statements and
branch predicates (with their literal constants), and its parameters. Edges connect the expected value to the nodes it
is compatible or incompatible with. Every feature depends on the *expected value / assertion polarity* and on
requirement- or code-derived evidence only (never on labels or on execution outcomes), so two oracles that share an
assertion site but differ in their expected value can receive different feature vectors.

Related work: Javadoc-derived oracles (Toradocu, Jdoctor), documentation-aware LLM oracle generation (Doc2OracLL,
AugmenTest) and doc/code consistency checking (Cascade) use documentation to *produce* oracles or to check code; SOEG
uses it as verification evidence for a *given* oracle. No novelty is claimed for the individual relations.
"""
from __future__ import annotations

import re
from functools import lru_cache

from .parse import parse, text, walk

SOEG_KEYS = [
    "sg_exp_present", "sg_exp_kind_num", "sg_exp_kind_str", "sg_exp_kind_bool", "sg_exp_kind_null",
    "sg_type_mismatch",              # expected-value kind incompatible with the focal return type
    "sg_exp_in_doc",                 # expected literal appears verbatim in the requirement
    "sg_doc_example_agree",          # a documented example with the same call has this result (+1) / another (-1)
    "sg_exp_is_return_const",        # expected equals a literal returned by some return statement of the focal method
    "sg_exp_near_pred_const",        # numeric expected within +-1 of (but != ) a branch-predicate constant
    "sg_exp_eq_pred_const",          # numeric expected equals a branch-predicate constant
    "sg_arg_is_pred_boundary",       # an argument literal equals a predicate constant +-1 (boundary input)
    "sg_exp_eq_arg",                 # expected equals an argument literal
    "sg_exp_num_min_dist_arg",       # log(1 + min |expected - numeric argument|)
    "sg_exp_small_int",              # expected in {-1, 0, 1}
    "sg_str_charset_from_args",      # share of expected-string characters present in the argument strings
    "sg_str_len_ratio",              # len(expected) / (1 + total argument string length)
    "sg_str_exp_substring_of_arg",   # expected string is a substring of an argument string
    "sg_null_rule_agree",            # doc 'null input -> null result' applied to a null argument: agree (+1) / contradict (-1)
    "sg_doc_never_null_contradict",  # doc says never null / empty, assertion expects null
    "sg_bool_doc_polarity",          # @return true/false wording overlaps the argument tokens with the asserted polarity
    "sg_doc_throws_on_arg",          # doc @throws condition mentions null and a null argument is passed
    "sg_n_constraints",              # number of extracted requirement constraints (log)
]

_NUM = re.compile(r"^[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?[lLfFdD]?$")
_STR = re.compile(r'^"(\\.|[^"\\])*"$')


def _unq(s: str) -> str:
    return s[1:-1] if _STR.match(s or "") else s


def _num(s: str):
    s = (s or "").strip().replace("_", "")
    s2 = re.sub(r"[lLfFdD]$", "", s)
    try:
        if s2.lower().startswith(("0x", "-0x")):
            return float(int(s2, 16))
        return float(s2)
    except ValueError:
        return None


def _kind(expected: str, assert_kind: str):
    if assert_kind in ("assertTrue", "assertFalse"):
        return "bool"
    if assert_kind in ("assertNull", "assertNotNull"):
        return "null"
    e = (expected or "").strip()
    if not e:
        return None
    if e in ("true", "false", "Boolean.TRUE", "Boolean.FALSE"):
        return "bool"
    if e == "null":
        return "null"
    if _STR.match(e) or e.startswith("'"):
        return "str"
    if _NUM.match(e) or (_num(e) is not None):
        return "num"
    return "expr"


@lru_cache(maxsize=4096)
def _method_facts(method_source: str):
    tree = parse("class __C {\n" + (method_source or "") + "\n}")
    ret_type, returns, preds, params = "", [], [], []
    for n in walk(tree.root_node):
        if n.type in ("method_declaration", "constructor_declaration") and not ret_type:
            t = n.child_by_field_name("type")
            ret_type = text(t) if t is not None else ("<init>" if n.type == "constructor_declaration" else "")
            ps = n.child_by_field_name("parameters")
            for p in (ps.named_children if ps is not None else []):
                nm = p.child_by_field_name("name")
                if nm is not None:
                    params.append(text(nm))
        if n.type == "return_statement" and n.named_children:
            returns.append(text(n.named_children[0]).strip())
        if n.type in ("if_statement", "while_statement", "ternary_expression", "for_statement", "do_statement"):
            c = n.child_by_field_name("condition")
            if c is not None:
                preds.append(text(c))
    pred_consts = set()
    for p in preds:
        for lit in re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?[lLfFdD]?(?![\w.])", p):
            v = _num(lit)
            if v is not None:
                pred_consts.add(v)
        for ch in re.findall(r"'(\\.|[^'\\])'", p):
            pred_consts.add(float(ord(ch[-1])))
    return ret_type, tuple(returns), frozenset(pred_consts), tuple(params)


@lru_cache(maxsize=8192)
def _arg_literals(actual: str):
    tree = parse("class __W { void __f() { Object __x = " + (actual or "null") + "; } }")
    nums, strs, nulls = [], [], 0
    for n in walk(tree.root_node):
        if n.type == "argument_list":
            for a in n.named_children:
                t = a.type
                if t in ("decimal_integer_literal", "decimal_floating_point_literal", "hex_integer_literal"):
                    v = _num(text(a))
                    if v is not None:
                        nums.append(v)
                elif t == "unary_expression" and _num(text(a).replace(" ", "")) is not None:
                    nums.append(_num(text(a).replace(" ", "")))
                elif t == "string_literal":
                    strs.append(_unq(text(a)))
                elif t == "character_literal":
                    strs.append(text(a)[1:-1])
                elif t == "null_literal":
                    nulls += 1
    return tuple(nums), tuple(strs), nulls


@lru_cache(maxsize=4096)
def _constraints(req: str):
    r = (req or "")
    low = r.lower()
    cons = []
    ret = re.findall(r"@return\s+(.+?)(?=@\w+|$)", r, re.S)
    thr = re.findall(r"@throws\s+(\w+)\s+(.+?)(?=@\w+|$)", r, re.S)
    examples = re.findall(r"([\w.]+\([^()]*\))\s*=\s*([^\n<]+)", r)
    null_rule = bool(re.search(r"null input (?:returns|returns null)|(?:a |)null (?:string |array |)input .{0,20}returns? null|"
                               r"returns? <code>null</code> if .{0,40}null|returns? null if .{0,40}null|"
                               r"\{@code null\} if .{0,40}null input", low))
    never_null = bool(re.search(r"never (?:returns? )?null|not null|non-null|never <code>null</code>", low))
    cons += [("return", x) for x in ret] + [("throws", e + " " + c) for e, c in thr] + [("example", e) for e in examples]
    if null_rule:
        cons.append(("null_rule", ""))
    if never_null:
        cons.append(("never_null", ""))
    return tuple(cons), tuple(examples), null_rule, never_null, tuple(ret), tuple(thr)


def soeg_features(inst: dict) -> dict:
    k = inst.get("assert_kind", "")
    exp = (inst.get("expected") or "").strip()
    act = inst.get("actual") or ""
    req = inst.get("requirement") or ""
    kind = _kind(exp, k)
    ret_type, returns, pred_consts, params = _method_facts(inst.get("method_source") or "")
    nums, strs, nulls = _arg_literals(act)
    cons, examples, null_rule, never_null, rets, thr = _constraints(req)
    f = dict.fromkeys(SOEG_KEYS, 0.0)
    f["sg_exp_present"] = 1.0 if exp else 0.0
    for kk in ("num", "str", "bool", "null"):
        f[f"sg_exp_kind_{kk}"] = 1.0 if kind == kk else 0.0
    rt = ret_type.replace("final ", "").strip()
    if kind == "bool" and rt and rt not in ("boolean", "Boolean", "Object", "<init>") and k in ("assertEquals",):
        f["sg_type_mismatch"] = 1.0
    if kind == "num" and rt in ("boolean", "String", "Boolean"):
        f["sg_type_mismatch"] = 1.0
    if kind == "str" and rt in ("int", "long", "double", "float", "boolean", "short", "byte"):
        f["sg_type_mismatch"] = 1.0
    if exp and len(exp) >= 2 and _unq(exp) and _unq(exp) in req:
        f["sg_exp_in_doc"] = 1.0
    call = re.sub(r"\s+", "", act)
    for e_call, e_res in examples:
        if re.sub(r"\s+", "", e_call).split(".")[-1] == call.split(".")[-1] and exp:
            f["sg_doc_example_agree"] = 1.0 if re.sub(r"\s+", "", e_res).rstrip(".;") == re.sub(r"\s+", "", exp) else -1.0
            break
    if exp and any(exp == r_ or _unq(exp) == _unq(r_) for r_ in returns):
        f["sg_exp_is_return_const"] = 1.0
    if kind == "bool" and k in ("assertTrue", "assertFalse"):
        lit = "true" if k == "assertTrue" else "false"
        f["sg_exp_is_return_const"] = 1.0 if lit in returns else 0.0
    if kind == "null":
        lit_null = k == "assertNull"
        if lit_null and "null" in returns:
            f["sg_exp_is_return_const"] = 1.0
    v = _num(exp) if kind == "num" else None
    if v is not None:
        if v in pred_consts:
            f["sg_exp_eq_pred_const"] = 1.0
        elif any(abs(v - c) == 1 for c in pred_consts):
            f["sg_exp_near_pred_const"] = 1.0
        if nums:
            d = min(abs(v - x) for x in nums)
            f["sg_exp_num_min_dist_arg"] = float(__import__("math").log1p(d))
            f["sg_exp_eq_arg"] = 1.0 if d == 0 else 0.0
        f["sg_exp_small_int"] = 1.0 if v in (-1.0, 0.0, 1.0) else 0.0
    if any(any(abs(x - c) <= 1 for c in pred_consts) for x in nums):
        f["sg_arg_is_pred_boundary"] = 1.0
    if kind == "str":
        e = _unq(exp)
        pool = "".join(strs)
        f["sg_str_charset_from_args"] = (sum(ch in pool for ch in e) / len(e)) if e else 1.0
        f["sg_str_len_ratio"] = len(e) / (1 + len(pool))
        f["sg_str_exp_substring_of_arg"] = 1.0 if e and any(e in s for s in strs) else 0.0
        f["sg_exp_eq_arg"] = 1.0 if e in strs else f["sg_exp_eq_arg"]
    if null_rule and nulls:
        expects_null = (k == "assertNull") or (exp == "null")
        expects_nonnull = (k == "assertNotNull") or (kind in ("str", "num", "bool") and k == "assertEquals")
        f["sg_null_rule_agree"] = 1.0 if expects_null else (-1.0 if expects_nonnull else 0.0)
    if never_null and ((k == "assertNull") or exp == "null"):
        f["sg_doc_never_null_contradict"] = 1.0
    if kind == "bool" and rets:
        doc_ret = " ".join(rets).lower()
        toks = set(re.findall(r"[a-z]{3,}", " ".join(strs).lower()))
        pol = "true" if k == "assertTrue" or exp in ("true", "Boolean.TRUE") else "false"
        m = re.search(pol + r" if (.{0,120})", doc_ret)
        if m and toks & set(re.findall(r"[a-z]{3,}", m.group(1))):
            f["sg_bool_doc_polarity"] = 1.0
    if nulls and any("null" in c.lower() for _, c in thr):
        f["sg_doc_throws_on_arg"] = 1.0
    f["sg_n_constraints"] = float(__import__("math").log1p(len(cons)))
    return f
