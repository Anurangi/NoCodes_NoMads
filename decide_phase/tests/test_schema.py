import unittest
from decide_phase.schema import DecisionContext, RiskAssessment, DecisionPlan, ApprovalRequest, DecisionResult


class TestSchema(unittest.TestCase):
    def test_decision_context_from_dict(self):
        data = {
            "incident_id": "INC-001",
            "analysis_payload": {"primary_issue": "cpu_spike"},
            "severity": "high",
            "tags": ["production"],
        }
        context = DecisionContext.from_dict(data)

        self.assertEqual(context.incident_id, "INC-001")
        self.assertEqual(context.analysis_payload["primary_issue"], "cpu_spike")
        self.assertEqual(context.severity, "high")
        self.assertIn("production", context.tags)

    def test_decision_result_to_dict(self):
        risk = RiskAssessment(risk_score=80, criticality="critical", approval_required=True, reasons=["test"])
        plan = DecisionPlan(plan_id="plan-1", incident_id="INC-001", summary="summary", actions=[], risk_assessment=risk)
        approval = ApprovalRequest(incident_id="INC-001", required=True, reason="review needed")
        result = DecisionResult(decision_plan=plan, approval_request=approval, status="pending_approval")

        output = result.to_dict()
        self.assertEqual(output["decision_plan"]["plan_id"], "plan-1")
        self.assertTrue(output["approval_request"]["required"])
        self.assertEqual(output["status"], "pending_approval")


if __name__ == "__main__":
    unittest.main()
