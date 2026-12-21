"""Typed decision primitives (Boolean / Choice / Score) and decision providers.

Inspired by the *typed decision* paradigm publicised by TypeSafe AI for Jev (a question is
answered with a typed value rather than free text). This module is an independent,
domain-restricted implementation: it shares no code, weights, data, interface or branding
with Jev and makes no claim about Jev's internals or performance.

Separation of concerns (formalization §4):
  * semantic oracle verdict  V in {VALID, INVALID, UNKNOWN}
  * operational action       a in {ACCEPT, REJECT, BUG_FINDING, HUMAN_REVIEW}
"""
from __future__ import annotations

import os
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field, asdict
from typing import Any, Optional

from .features import Evidence, graph_features, requirement_alignment

VERDICTS = ("VALID", "INVALID", "UNKNOWN")
ACTIONS = ("ACCEPT", "REJECT", "BUG_FINDING", "HUMAN_REVIEW")


@dataclass
class BooleanDecision:
    question: str
    value: bool
    probability: Optional[float]  # None when the decision is deterministic
    kind: str  # "deterministic" | "calibrated_probability"
    evidence: list[str] = field(default_factory=list)


@dataclass
class ChoiceDecision:
    question: str
    options: list[str]
    choice: str
    probabilities: dict[str, float]
    evidence: list[str] = field(default_factory=list)


@dataclass
class ScoreDecision:
    name: str
    value: float
    kind: str  # "calibrated_probability" | "heuristic_score" (NOT a probability)
    evidence: list[str] = field(default_factory=list)


@dataclass
class OracleVerification:
    instance_id: str
    provider: str
    booleans: list[BooleanDecision]
    verdict: ChoiceDecision
    action: ChoiceDecision
    scores: list[ScoreDecision]
    explanation: list[tuple[str, float]]
    threshold: float
    latency_ms: float
    model_version: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class DecisionProvider(ABC):
    name = "abstract"

    @abstractmethod
    def verify(self, instance: dict) -> OracleVerification: ...


def evidence_sufficiency(ev: Evidence) -> float:
    """Heuristic score in [0,1] (not a probability): share of evidence channels available."""
    g = graph_features(ev)
    parts = [
        bool((ev.get("requirement") or "").strip()),
        bool(ev.get("cfg", {}).get("nodes")),
        g["c_has_cov"] > 0,
        ev.get("exec_buggy") in ("P", "F", "E"),
    ]
    return sum(parts) / len(parts)


def operational_action(verdict: str, exec_outcome: str, structurally_valid: bool) -> tuple[str, list[str]]:
    """Deterministic rules R1-R5 (formalization §4)."""
    if not structurally_valid:
        return "HUMAN_REVIEW", ["R1: structurally invalid tests are never accepted automatically"]
    if verdict == "UNKNOWN":
        return "HUMAN_REVIEW", ["R4: low confidence or insufficient evidence"]
    if verdict == "INVALID":
        return "REJECT", ["R3: invalid oracle"]
    if exec_outcome in ("F", "E"):
        return "BUG_FINDING", ["R2: valid oracle conflicts with observed behaviour -> report defect, do not repair the test"]
    return "ACCEPT", ["R5: valid oracle, stable pass"]


class LocalDecisionProvider(DecisionProvider):
    """Runs entirely on local CPU; no network, no paid API."""

    name = "local"

    def __init__(self, model, model_version: str = "tier1-lr-platt", min_sufficiency: float = 0.5):
        self.model = model
        self.model_version = model_version
        self.min_sufficiency = min_sufficiency

    def verify(self, instance: dict) -> OracleVerification:
        t0 = time.perf_counter()
        ev = Evidence(instance)
        p_valid = float(self.model.predict_proba([instance])[0])
        conf = max(p_valid, 1 - p_valid)
        suff = evidence_sufficiency(ev)
        ra = requirement_alignment(ev)
        structurally_valid = not instance.get("parse_error", False) and bool(instance.get("assert_text"))
        tau = self.model.tau if self.model.abstain else 0.5
        if conf < tau or suff < self.min_sufficiency:
            verdict = "UNKNOWN"
        else:
            verdict = "VALID" if p_valid >= 0.5 else "INVALID"
        exec_o = ev.get("exec_buggy", "P")
        action, why = operational_action(verdict, exec_o, structurally_valid)
        req_ev = [f"javadoc examples={ra['doc_n_examples']}, same-call={ra['doc_same_call']}, status={ra['doc_status']}"]
        booleans = [
            BooleanDecision("Is the assertion supported by the requirement?",
                            ra["doc_status"] == 1, None, "deterministic", req_ev),
            BooleanDecision("Is the test structurally valid?", structurally_valid, None, "deterministic",
                            ["parsed by tree-sitter; compiled and executed in sandbox"]),
            BooleanDecision("Is sufficient evidence available?", suff >= self.min_sufficiency, None,
                            "deterministic", [f"evidence sufficiency score={suff:.2f}"]),
            BooleanDecision("Does a legitimate oracle conflict with the observed behaviour?",
                            verdict == "VALID" and exec_o in ("F", "E"),
                            p_valid if exec_o in ("F", "E") else None,
                            "calibrated_probability" if exec_o in ("F", "E") else "deterministic",
                            [f"outcome on implementation under test = {exec_o}"]),
        ]
        pr = {"VALID": p_valid, "INVALID": 1 - p_valid}
        lat = (time.perf_counter() - t0) * 1000
        return OracleVerification(
            instance_id=instance.get("instance_id", "?") if "instance_id" in instance else "?",
            provider=self.name,
            booleans=booleans,
            verdict=ChoiceDecision("Oracle validity verdict", list(VERDICTS), verdict, pr,
                                   [f"confidence={conf:.3f} vs frozen threshold tau={tau:.3f}"]),
            action=ChoiceDecision("Operational action", list(ACTIONS), action, {}, why),
            scores=[
                ScoreDecision("oracle_validity", p_valid, "calibrated_probability" if self.model.calibrate else "uncalibrated_score"),
                ScoreDecision("probability_of_oracle_invalidity", 1 - p_valid,
                              "calibrated_probability" if self.model.calibrate else "uncalibrated_score"),
                ScoreDecision("confidence", conf, "derived_from_calibrated_probability"),
                ScoreDecision("requirement_alignment", (ra["doc_status"] + 1) / 2, "heuristic_score",
                              req_ev),
                ScoreDecision("evidence_sufficiency", suff, "heuristic_score"),
            ],
            explanation=self.model.explain(instance),
            threshold=tau,
            latency_ms=lat,
            model_version=self.model_version,
        )


class ProviderNotConfigured(RuntimeError):
    pass


class OptionalExternalDecisionProvider(DecisionProvider):
    """Adapter for an authorised external typed-decision service (e.g. Jev).

    Disabled by default. It refuses to run unless ALL of the following are set explicitly:
      GO_EXTERNAL_ENDPOINT, GO_EXTERNAL_API_KEY, GO_EXTERNAL_BUDGET_USD (>0) and
      GO_EXTERNAL_PERMISSION=granted.
    No request format of any proprietary service is hard-coded; the payload is the
    project's own JSON schema (schemas/verification_input.schema.json). Results produced
    through this adapter must be reported as measurements of that service, and results
    of a mock must never be reported as such.
    """

    name = "external"

    def __init__(self):
        self.endpoint = os.environ.get("GO_EXTERNAL_ENDPOINT")
        self.key = os.environ.get("GO_EXTERNAL_API_KEY")
        self.budget = float(os.environ.get("GO_EXTERNAL_BUDGET_USD", "0") or 0)
        self.permission = os.environ.get("GO_EXTERNAL_PERMISSION") == "granted"

    def configured(self) -> bool:
        return bool(self.endpoint and self.key and self.budget > 0 and self.permission)

    def verify(self, instance: dict) -> OracleVerification:
        if not self.configured():
            raise ProviderNotConfigured("external provider disabled: credentials, budget and permission required")
        raise NotImplementedError("bind the authorised service's documented API here (see docs/architecture/providers.md)")
