from __future__ import annotations
from typing import Optional
import uuid
from decide_phase.schema import (
    ApprovalRequest,
    DecisionContext,
    DecisionPlan,
    DecisionResult,
)
from decide_phase.agents import DiagnoserAgent, RemediatorAgent, ValidatorAgent
from decide_phase.risk import RiskClassifier, ApprovalPolicy


class DecisionOrchestrator:
    def __init__(self,
                 diagnoser: Optional[DiagnoserAgent] = None,
                 remediator: Optional[RemediatorAgent] = None,
                 validator: Optional[ValidatorAgent] = None,
                 risk_classifier: Optional[RiskClassifier] = None,
                 approval_policy: Optional[ApprovalPolicy] = None):
        self.diagnoser = diagnoser or DiagnoserAgent()
        self.remediator = remediator or RemediatorAgent()
        self.validator = validator or ValidatorAgent()
        self.risk_classifier = risk_classifier or RiskClassifier()
        self.approval_policy = approval_policy or ApprovalPolicy()

    def decide(self, context: DecisionContext) -> DecisionResult:
        diagnosis = self.diagnoser.execute(context)
        remediation = self.remediator.execute(context, diagnosis)
        validation = self.validator.execute(context, remediation)
        risk_assessment = self.risk_classifier.classify(context, diagnosis, remediation, validation)
        approval_output = self.approval_policy.evaluate(risk_assessment)

        plan = DecisionPlan(
            plan_id=str(uuid.uuid4()),
            incident_id=context.incident_id,
            summary=diagnosis.get("diagnosis_summary", "Decision plan created."),
            actions=remediation.get("actions", []),
            risk_assessment=risk_assessment,
        )

        approval_request = ApprovalRequest(
            incident_id=context.incident_id,
            required=approval_output["required"],
            reason=approval_output["reason"],
            approver_role=approval_output["approver_role"],
            details={
                "diagnosis": diagnosis,
                "validation": validation,
                "risk_reasons": risk_assessment.reasons,
            },
        )

        status = "pending_approval" if approval_request.required else "approved"

        return DecisionResult(
            decision_plan=plan,
            approval_request=approval_request,
            status=status,
        )
