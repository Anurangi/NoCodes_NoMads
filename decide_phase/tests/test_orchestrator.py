import unittest
from decide_phase.schema import DecisionContext
from decide_phase.orchestrator import DecisionOrchestrator


class TestOrchestrator(unittest.TestCase):
    def test_decision_flow_auto_approve(self):
        context = DecisionContext.from_dict(
            {
                "incident_id": "INC-002",
                "analysis_payload": {"primary_issue": "cpu_spike", "messages": ["CPU usage high"]},
                "severity": "medium",
                "tags": ["staging"],
            }
        )
        orchestrator = DecisionOrchestrator()
        result = orchestrator.decide(context)

        self.assertEqual(result.decision_plan.incident_id, "INC-002")
        self.assertEqual(result.status, "approved")
        self.assertFalse(result.approval_request.required)
        self.assertGreaterEqual(result.decision_plan.risk_assessment.risk_score, 30)

    def test_decision_flow_requires_approval(self):
        context = DecisionContext.from_dict(
            {
                "incident_id": "INC-003",
                "analysis_payload": {"primary_issue": "service_error", "messages": ["Error rate spike"]},
                "severity": "critical",
                "tags": ["production", "critical"],
            }
        )
        orchestrator = DecisionOrchestrator()
        result = orchestrator.decide(context)

        self.assertEqual(result.decision_plan.incident_id, "INC-003")
        self.assertEqual(result.status, "pending_approval")
        self.assertTrue(result.approval_request.required)
        self.assertEqual(result.approval_request.approver_role, "ops_lead")


if __name__ == "__main__":
    unittest.main()
