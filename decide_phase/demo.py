from __future__ import annotations
import json
from decide_phase.schema import DecisionContext
from decide_phase.orchestrator import DecisionOrchestrator


def create_sample_context() -> DecisionContext:
    return DecisionContext.from_dict(
        {
            "incident_id": "DEMO-001",
            "analysis_payload": {
                "primary_issue": "service_error",
                "messages": [
                    "Service error rate has increased",
                    "Several backend nodes returned 500 responses"
                ],
                "confidence": 0.92,
            },
            "severity": "critical",
            "tags": ["production", "critical"],
            "previous_history": {
                "last_incident": "INC-000",
                "resolved": True,
            },
        }
    )


def run_demo() -> None:
    context = create_sample_context()
    orchestrator = DecisionOrchestrator()
    result = orchestrator.decide(context)
    print(json.dumps(result.to_dict(), indent=2))


if __name__ == "__main__":
    run_demo()
