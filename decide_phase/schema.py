from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional
import datetime


def now_iso() -> str:
    return datetime.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


@dataclass
class DecisionContext:
    incident_id: str
    analysis_payload: Dict[str, Any]
    causal_inference: str = ""
    severity: str = "low"
    tags: List[str] = field(default_factory=list)
    previous_history: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=now_iso)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DecisionContext":
        return cls(
            incident_id=str(data.get("incident_id", "unknown")),
            analysis_payload=data.get("analysis_payload", {}),
            causal_inference=data.get("causal_inference", ""),
            severity=data.get("severity", "low"),
            tags=list(data.get("tags", [])),
            previous_history=data.get("previous_history", {}),
            timestamp=data.get("timestamp", now_iso()),
        )


@dataclass
class RiskAssessment:
    risk_score: int
    criticality: str
    approval_required: bool
    reasons: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class DecisionPlan:
    plan_id: str
    incident_id: str
    summary: str
    actions: List[Dict[str, Any]]
    risk_assessment: RiskAssessment

    def to_dict(self) -> Dict[str, Any]:
        payload = asdict(self)
        payload["risk_assessment"] = self.risk_assessment.to_dict()
        return payload


@dataclass
class ApprovalRequest:
    incident_id: str
    required: bool
    reason: str
    approver_role: str = "ops_lead"
    details: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class DecisionResult:
    decision_plan: DecisionPlan
    approval_request: ApprovalRequest
    status: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "decision_plan": self.decision_plan.to_dict(),
            "approval_request": self.approval_request.to_dict(),
            "status": self.status,
        }
