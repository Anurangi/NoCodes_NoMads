from __future__ import annotations
from typing import Any, Dict, List
from decide_phase.schema import DecisionContext, RiskAssessment
from decide_phase.config import settings


class RiskClassifier:
    def classify(
        self,
        context: DecisionContext,
        diagnosis: Dict[str, Any],
        remediation: Dict[str, Any],
        validation: Dict[str, Any],
    ) -> RiskAssessment:
        score = 20
        reasons: List[str] = []
        severity = context.severity.lower()

        if severity in {"critical", "sev1", "high"}:
            score += 40
            reasons.append("Incident severity is elevated.")

        if any(tag.lower() in {"production", "data-loss", "security", "critical"} for tag in context.tags):
            score += 20
            reasons.append("Context contains high-impact tags.")

        if diagnosis.get("primary_issue") not in {None, "unknown"}:
            score += 10
            reasons.append("Primary issue identified for remediation.")

        if not validation.get("valid", False):
            score += 20
            reasons.append("Validation failed or remediator actions are incomplete.")

        if any(action.get("type") == "notify_oncall" for action in remediation.get("actions", [])):
            score += 10
            reasons.append("On-call notification is recommended for this incident.")

        score = min(max(score, 0), 100)

        if score >= 70:
            criticality = "critical"
        elif score >= 50:
            criticality = "high"
        elif score >= 30:
            criticality = "medium"
        else:
            criticality = "low"

        approval_required = score >= settings.approval_threshold
        if approval_required:
            reasons.append("Risk score exceeds the configured approval threshold.")

        return RiskAssessment(
            risk_score=score,
            criticality=criticality,
            approval_required=approval_required,
            reasons=reasons,
        )


class ApprovalPolicy:
    def evaluate(self, assessment: RiskAssessment) -> Dict[str, Any]:
        required = assessment.approval_required
        reason = "Human approval required." if required else "Auto-approved for routine decision."
        return {
            "required": required,
            "reason": reason,
            "approver_role": "ops_lead" if required else "auto_executor",
        }
