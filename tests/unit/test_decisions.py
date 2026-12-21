from goengine.decisions import operational_action
from goengine.features import requirement_alignment, Evidence, doc_examples


def test_rules():
    assert operational_action("VALID", "P", True)[0] == "ACCEPT"
    assert operational_action("VALID", "F", True)[0] == "BUG_FINDING"
    assert operational_action("VALID", "E", True)[0] == "BUG_FINDING"
    assert operational_action("INVALID", "F", True)[0] == "REJECT"
    assert operational_action("UNKNOWN", "P", True)[0] == "HUMAN_REVIEW"
    # R1: a structurally invalid test is never accepted, whatever the verdict
    assert operational_action("VALID", "P", False)[0] == "HUMAN_REVIEW"


def test_failing_valid_test_is_never_repaired():
    # a failing legitimate oracle must surface as a bug finding, not be rejected
    assert operational_action("VALID", "F", True)[0] != "REJECT"


DOC = """<pre>
 StringUtils.abbreviate(null, *)      = null
 StringUtils.abbreviate("abcdefg", 6) = "abc..."
 StringUtils.isEmpty("")        = true
</pre>"""


def test_doc_examples_parsed():
    ex = doc_examples(DOC)
    assert ("abbreviate", '"abcdefg",6', '"abc..."') in ex


def _ev(kind, exp, act):
    return Evidence({"assert_kind": kind, "expected": exp, "actual": act, "requirement": DOC})


def test_alignment_match_conflict_none():
    assert requirement_alignment(_ev("assertEquals", '"abc..."', 'StringUtils.abbreviate("abcdefg", 6)'))["doc_status"] == 1
    assert requirement_alignment(_ev("assertEquals", '"abcd..."', 'StringUtils.abbreviate("abcdefg", 6)'))["doc_status"] == -1
    assert requirement_alignment(_ev("assertTrue", "", 'StringUtils.isEmpty("")'))["doc_status"] == 1
    assert requirement_alignment(_ev("assertFalse", "", 'StringUtils.isEmpty("")'))["doc_status"] == -1
    assert requirement_alignment(_ev("assertEquals", '"x"', 'StringUtils.trim("x")'))["doc_status"] == 0
