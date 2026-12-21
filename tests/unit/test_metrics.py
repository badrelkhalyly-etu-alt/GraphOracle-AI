import numpy as np
from goengine.metrics import selective_metrics, brier, ece, aurc, bug_detection


def test_selective_definitions():
    y = [1, 1, 0, 0]
    yhat = [1, np.nan, 1, 0]
    m = selective_metrics(y, yhat)
    assert m["decision_coverage"] == 0.75 and m["human_review_rate"] == 0.25
    assert abs(m["selective_risk"] - 1 / 3) < 1e-9
    assert m["false_acceptance_rate"] == 0.5      # 1 of 2 invalid accepted
    assert m["false_rejection_rate"] == 0.0       # abstention is not a rejection
    assert m["accuracy_effective"] == 0.5


def test_calibration_metrics():
    y = np.array([0, 1, 1, 0])
    assert brier(y, y) == 0 and ece(y, y.astype(float)) == 0
    assert 0 <= aurc(y, np.array([0.1, 0.9, 0.6, 0.4])) <= 1


def test_bug_detection():
    r = bug_detection(["b1", "b1", "b2"], ["F", "P", "F"], [1, 1, 1], [1, 1, np.nan])
    assert r["bugs_detectable"] == 2 and r["bugs_detected"] == 1
