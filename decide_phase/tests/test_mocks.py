import unittest
from decide_phase.mocks import MockDiagnoserAgent, MockRemediatorAgent, MockValidatorAgent
from decide_phase.schema import DecisionContext
from decide_phase.orchestrator import DecisionOrchestrator


class TestMockAgents(unittest.TestCase):
    def test_mock_agent_execution(self):
        diagnosis_payload = {
            "diagnosis_summary": "Mock diagnosis",
            "primary_issue": "mock_issue",
            "confidence": 0.99,
        }
        remediation_payload = {
            "actions": [{"type": "mock_action", "description": "Mock action."}],
            "remediation_strategy": "mock",
            "notes": "Mock notes.",
        }
        validation_payload = {
            "valid": True,
            "validation_notes": [],
            "action_count": 1,
        }

        diagnoser = MockDiagnoserAgent(diagnosis_payload)
        remediator = MockRemediatorAgent(remediation_payload)
        validator = MockValidatorAgent(validation_payload)

        context = DecisionContext.from_dict(
            {
                "incident_id": "INC-MOCK",
                "analysis_payload": {},
                "severity": "low",
                "tags": ["test"],
            }
        )

        self.assertEqual(diagnoser.execute(context), diagnosis_payload)
        self.assertEqual(remediator.execute(context, diagnosis_payload), remediation_payload)
        self.assertEqual(validator.execute(context, remediation_payload), validation_payload)

    def test_orchestrator_with_mock_agents(self):
        diagnosis_payload = {
            "diagnosis_summary": "Mock diagnosis",
            "primary_issue": "mock_issue",
            "confidence": 0.99,
        }
        remediation_payload = {
            "actions": [{"type": "mock_action", "description": "Mock action."}],
            "remediation_strategy": "mock",
            "notes": "Mock notes.",
        }
        validation_payload = {
            "valid": True,
            "validation_notes": [],
            "action_count": 1,
        }

        context = DecisionContext.from_dict(
            {
                "incident_id": "INC-MOCK-PIPELINE",
                "analysis_payload": {},
                "severity": "low",
                "tags": ["test"],
            }
        )

        orchestrator = DecisionOrchestrator(
            diagnoser=MockDiagnoserAgent(diagnosis_payload),
            remediator=MockRemediatorAgent(remediation_payload),
            validator=MockValidatorAgent(validation_payload),
        )

        result = orchestrator.decide(context)
        self.assertEqual(result.decision_plan.incident_id, "INC-MOCK-PIPELINE")
        self.assertEqual(result.decision_plan.actions, remediation_payload["actions"])
        self.assertEqual(result.approval_request.required, False)
        self.assertEqual(result.status, "approved")


if __name__ == "__main__":
    unittest.main()
