from __future__ import annotations
from typing import Any, Dict
from decide_phase.agents import BaseDecisionAgent


class MockDecisionAgent(BaseDecisionAgent):
    def __init__(self, result: Dict[str, Any], name: str = "mock-agent") -> None:
        self.name = name
        self._result = result

    def execute(self, context: Any, payload: Dict[str, Any] = None) -> Dict[str, Any]:
        return self._result


class MockDiagnoserAgent(MockDecisionAgent):
    def __init__(self, diagnosis: Dict[str, Any]) -> None:
        super().__init__(result=diagnosis, name="mock-diagnoser")


class MockRemediatorAgent(MockDecisionAgent):
    def __init__(self, remediation: Dict[str, Any]) -> None:
        super().__init__(result=remediation, name="mock-remediator")


class MockValidatorAgent(MockDecisionAgent):
    def __init__(self, validation: Dict[str, Any]) -> None:
        super().__init__(result=validation, name="mock-validator")


class MockAgentFactory:
    @staticmethod
    def create_pipeline(
        diagnosis: Dict[str, Any],
        remediation: Dict[str, Any],
        validation: Dict[str, Any],
    ) -> Dict[str, BaseDecisionAgent]:
        return {
            "diagnoser": MockDiagnoserAgent(diagnosis),
            "remediator": MockRemediatorAgent(remediation),
            "validator": MockValidatorAgent(validation),
        }
