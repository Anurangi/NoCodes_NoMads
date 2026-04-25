from typing import List
from observe.collectors.mock_data import generate_mock_traces
from observe.models.incident import create_incident, Incident

class TraceCollector:
    def run(self) -> List[Incident]:
        traces = generate_mock_traces()
        incidents = []

        for trace in traces:
            if trace["latency_ms"] > 1500:
                incidents.append(create_incident(
                    "MEDIUM", "trace",
                    "High latency detected",
                    f"Latency is {trace['latency_ms']} ms",
                    {"service": "app"},
                    {"traces": [trace]}
                ))

        return incidents
