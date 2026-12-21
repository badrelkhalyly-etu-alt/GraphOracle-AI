"""Java parsing helpers built on tree-sitter-java.

Why tree-sitter (see docs/architecture/cfg-tool-selection.md):
  * error-tolerant: AI-generated tests frequently do not compile; a CFG/AST must
    still be extractable from partially broken sources;
  * source-level: assertions, Javadoc requirements and line numbers are needed,
    which bytecode frameworks (ASM, SootUp, WALA) lose or require a full build for;
  * embeddable in the Python decision pipeline without a JVM build step.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from typing import Iterator, Optional

import tree_sitter as ts
import tree_sitter_java as tsj


@lru_cache(maxsize=1)
def _parser() -> ts.Parser:
    return ts.Parser(ts.Language(tsj.language()))


def parse(source: str | bytes) -> ts.Tree:
    if isinstance(source, str):
        source = source.encode("utf-8")
    return _parser().parse(source)


def text(node: ts.Node) -> str:
    return node.text.decode("utf-8", errors="replace") if node is not None else ""


def walk(node: ts.Node) -> Iterator[ts.Node]:
    stack = [node]
    while stack:
        n = stack.pop()
        yield n
        stack.extend(reversed(n.children))


@dataclass
class MethodInfo:
    class_name: str
    name: str
    params: str
    start_line: int  # 1-based
    end_line: int
    node: ts.Node = field(repr=False)
    javadoc: str = ""
    is_test: bool = False

    @property
    def signature(self) -> str:
        return f"{self.class_name}.{self.name}{self.params}"


def _javadoc_before(node: ts.Node) -> str:
    prev = node.prev_named_sibling
    if prev is not None and prev.type == "block_comment" and text(prev).startswith("/**"):
        return clean_javadoc(text(prev))
    return ""


def clean_javadoc(raw: str) -> str:
    lines = []
    for ln in raw.splitlines():
        ln = ln.strip()
        ln = ln.removeprefix("/**").removesuffix("*/").lstrip("*").strip()
        lines.append(ln)
    return "\n".join(l for l in lines if l).strip()


def iter_methods(tree: ts.Tree) -> Iterator[MethodInfo]:
    """Yield methods and constructors with their enclosing (outermost-first) class name."""

    def rec(node: ts.Node, cls: list[str]):
        for ch in node.children:
            if ch.type in ("class_declaration", "enum_declaration", "interface_declaration", "record_declaration"):
                nm = ch.child_by_field_name("name")
                yield from rec(ch, cls + [text(nm)])
            elif ch.type in ("method_declaration", "constructor_declaration"):
                nm = text(ch.child_by_field_name("name"))
                params = text(ch.child_by_field_name("parameters"))
                mods = next((c for c in ch.children if c.type == "modifiers"), None)
                is_test = (mods is not None and "@Test" in text(mods)) or nm.startswith("test")
                yield MethodInfo(
                    class_name=".".join(cls) or "<anon>", name=nm, params=params,
                    start_line=ch.start_point[0] + 1, end_line=ch.end_point[0] + 1,
                    node=ch, javadoc=_javadoc_before(ch), is_test=is_test,
                )
                # do not descend into anonymous/local classes of methods for top-level listing
            else:
                yield from rec(ch, cls)

    yield from rec(tree.root_node, [])


def find_methods(source: str, name: str, class_name: Optional[str] = None) -> list[MethodInfo]:
    tree = parse(source)
    out = [m for m in iter_methods(tree) if m.name == name]
    if class_name:
        out = [m for m in out if m.class_name.split(".")[-1] == class_name.split(".")[-1]] or out
    return out


def package_of(source: str) -> str:
    tree = parse(source)
    for n in tree.root_node.children:
        if n.type == "package_declaration":
            return text(n).replace("package", "").replace(";", "").strip()
    return ""


def has_errors(tree: ts.Tree) -> bool:
    return tree.root_node.has_error
