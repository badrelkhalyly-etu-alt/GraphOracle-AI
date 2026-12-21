"""Ground-truth fields must be unreachable from feature builders."""
import pytest
from goengine.features import Evidence, LeakageError, scalar_features, text_document, FORBIDDEN_KEYS

INST = {
    "assert_kind": "assertEquals", "assert_text": 'assertEquals("abc", StringUtils.trim(" abc "));',
    "expected": '"abc"', "actual": 'StringUtils.trim(" abc ")', "message": "", "traced_from": "",
    "focal": {"method": "trim", "signature": "StringUtils.trim(String str)", "file": "x"},
    "requirement": 'StringUtils.trim(" abc ") = "abc"', "cfg": {"nodes": [], "edges": [], "metrics": {}},
    "coverage": {}, "exec_buggy": "P",
    "label": "VALID", "label_cell": "PP", "label_exec_fixed": "P", "variant": "dev", "parent": "x",
}


def test_evidence_hides_labels():
    ev = Evidence(INST)
    for k in FORBIDDEN_KEYS:
        with pytest.raises(LeakageError):
            ev[k]


def test_features_invariant_to_labels():
    a = dict(INST)
    b = dict(INST, label="INVALID", label_cell="PF", label_exec_fixed="F", variant="obs")
    na, Xa, _ = scalar_features([a])
    nb, Xb, _ = scalar_features([b])
    assert na == nb and (Xa == Xb).all()
    assert text_document(Evidence(a)) == text_document(Evidence(b))


def test_feature_names_contain_no_label_terms():
    names, _, _ = scalar_features([INST])
    assert not any(n.startswith("label") or n == "variant" for n in names)
