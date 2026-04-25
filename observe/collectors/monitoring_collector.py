from typing import List
from observe.collectors.mock_data import generate_mock_metrics
from observe.models.incident import create_incident, Incident

class MonitoringCollector:
    def run(self) -> List[Incident]:
        metrics = generate_mock_metrics()
        incidents = []

        for metric in metrics:
            if metric["name"] == "cpu_usage" and metric["value"] > 90:
                incidents.append(create_incident(
                    "HIGH", "monitoring",
                    "High CPU usage",
                    f"CPU usage is {metric['value']}%",
                    {"service": "app"},
                    {"metrics": [metric]}
                ))

        return incidents
