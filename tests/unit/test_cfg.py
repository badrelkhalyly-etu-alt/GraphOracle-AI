"""CFG extraction validated against manually constructed expectations."""
from pathlib import Path
import pytest
from goanalyzer.cfg import cfg_from_source, bounded_paths

SRC = (Path(__file__).resolve().parents[2] / "java-analyzer/tests/fixtures/Fixtures.java").read_text()


def g(name):
    return cfg_from_source(SRC, name)


def kinds(c):
    return sorted((e.kind for e in c.edges))


def test_straight_line():
    c = g("straight")
    m = c.metrics()
    # ENTRY, decl, return, EXIT  (EXC_EXIT unreachable: no throwing stmt)
    assert m["n_nodes"] == 4 and m["n_edges"] == 3
    assert m["cyclomatic_graph"] == 1


def test_if_else():
    c = g("ifElse")
    m = c.metrics()
    assert m["n_predicates"] == 1
    assert "TRUE" in kinds(c) and "FALSE" in kinds(c)
    assert m["cyclomatic_graph"] == 2 == m["cyclomatic_decisions"]


def test_while_back_edge():
    c = g("whileLoop")
    m = c.metrics()
    assert m["n_loops"] == 1 and m["n_back_edges"] == 1
    assert m["cyclomatic_graph"] == 2


def test_for_break_continue():
    c = g("forBreakContinue")
    ks = kinds(c)
    assert "BREAK" in ks and "CONTINUE" in ks and "BACK" in ks
    assert c.metrics()["cyclomatic_decisions"] == 4  # for + 2 ifs + 1


def test_try_catch_exception_edge():
    c = g("tryCatch")
    m = c.metrics()
    assert m["n_catch"] == 1 and "EXC" in kinds(c)
    assert m["n_returns"] == 2


def test_switch_fallthrough_and_default():
    c = g("sw")
    ks = kinds(c)
    # one CASE edge per label group (case 2: case 3: share a group)
    assert ks.count("CASE") == 2 and ks.count("DEFAULT") == 1
    assert "BREAK" in ks
    assert c.metrics()["cyclomatic_decisions"] == 4


def test_throw_reaches_exceptional_exit():
    c = g("thrower")
    assert any(e.kind == "THROW" and e.dst == c.exc_exit for e in c.edges)


def test_short_circuit_counted_not_split():
    c = g("shortCircuit")
    m = c.metrics()
    assert m["cyclomatic_graph"] == 1 and m["cyclomatic_decisions"] == 3


def test_do_while():
    c = g("doWhile")
    assert c.metrics()["n_back_edges"] == 1


def test_bounded_paths_terminate_on_loops():
    c = g("whileLoop")
    ps = bounded_paths(c, max_paths=50)
    assert 1 <= len(ps) <= 50 and all(p[-1] in (c.exit, c.exc_exit) for p in ps)


def test_exports():
    c = g("ifElse")
    assert '"nodes"' in c.to_json()
    assert c.to_graphml().startswith("<?xml")


def test_error_tolerant_parsing():
    broken = "class T { int f(int x) { if (x > 0 { return 1; } return 0; } }"
    c = cfg_from_source(broken, "f")
    assert c.metrics()["n_nodes"] >= 3
