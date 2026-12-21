"""Lightweight source-level mutation of a single Java method (baseline B3).

PIT could not be resolved in the offline build environment (Maven Central unreachable),
so B3 uses a small, documented operator set applied to the focal method only:
  ROR  relational operator replacement   (<  <=, >  >=, ==  !=)
  COR  conditional operator replacement  (&& ||)
  AOR  arithmetic operator replacement   (+ -, * /)
  NEG  negation of an if/while condition
  CRP  integer constant +1
Stillborn (non-compiling) mutants are discarded. The PIT path is kept for the Docker
image (java-analyzer/pom.xml) and can replace this module when Maven is reachable.
"""
from __future__ import annotations

import random

from .parse import parse, walk, text

SWAP = {"<": "<=", "<=": "<", ">": ">=", ">=": ">", "==": "!=", "!=": "==",
        "&&": "||", "||": "&&", "+": "-", "-": "+", "*": "/", "/": "*"}
OPCLASS = {"<": "ROR", "<=": "ROR", ">": "ROR", ">=": "ROR", "==": "ROR", "!=": "ROR",
           "&&": "COR", "||": "COR", "+": "AOR", "-": "AOR", "*": "AOR", "/": "AOR"}


def mutants(file_source: str, start_line: int, end_line: int, k: int, seed: int):
    """Yield up to k*3 candidate (operator, description, mutated_file_source) tuples."""
    src = file_source.encode("utf-8")
    tree = parse(src)
    cands = []
    for n in walk(tree.root_node):
        ln = n.start_point[0] + 1
        if not (start_line <= ln <= end_line):
            continue
        if n.type == "binary_expression":
            op = next((c for c in n.children if not c.is_named), None)
            if op is not None and text(op) in SWAP:
                cands.append((OPCLASS[text(op)], f"{text(op)}->{SWAP[text(op)]} @L{ln}",
                              op.start_byte, op.end_byte, SWAP[text(op)].encode()))
        elif n.type in ("if_statement", "while_statement"):
            c = n.child_by_field_name("condition")
            if c is not None:
                cands.append(("NEG", f"negate condition @L{ln}", c.start_byte, c.end_byte,
                              b"(!" + src[c.start_byte:c.end_byte] + b")"))
        elif n.type == "decimal_integer_literal":
            t = text(n).rstrip("lL")
            if t.isdigit() and len(t) < 9:
                cands.append(("CRP", f"{t}->{int(t)+1} @L{ln}", n.start_byte, n.end_byte,
                              str(int(t) + 1).encode() + (b"L" if text(n)[-1:] in "lL" else b"")))
    rng = random.Random(seed)
    rng.shuffle(cands)
    for op, desc, s, e, rep in cands[: k * 3]:
        yield op, desc, (src[:s] + rep + src[e:]).decode("utf-8")
