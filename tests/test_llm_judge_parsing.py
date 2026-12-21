"""Bookkeeping tests for the B7 judge (no model involved)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments/advanced"))
import llm_judge as J  # noqa: E402


def test_strict_parse():
    assert J.parse('{"verdict": "INVALID", "confidence": 0.8, "reason": "x"}') == ("INVALID", 0.8)
    assert J.parse('text {"verdict":"VALID","confidence":1}') == ("VALID", 1.0)
    assert J.parse("It is valid.")[0] == "UNPARSABLE"
    assert J.parse('{"verdict": "VALID", "confidence": 1.4}')[0] == "UNPARSABLE"   # never repaired


def test_decision_and_pvalid():
    assert J.decision("VALID", 0.9, 0.8) == "ACCEPT" and J.decision("INVALID", 0.9, 0.8) == "REJECT"
    assert J.decision("UNPARSABLE", float("nan"), 0.5) == "REVIEW"
    assert J.p_valid("INVALID", 0.9) == 0.09999999999999998 or abs(J.p_valid("INVALID", 0.9) - 0.1) < 1e-9


def test_prompt_has_no_reference_implementation():
    i = {"requirement": "Returns x.", "method_source": "int f(){return 1;}", "assert_text": "assertEquals(1, f());",
         "exec_buggy": "P"}
    p = J.build_prompt(i)
    assert "fixed" not in p.lower() and "assertEquals(1, f());" in p
