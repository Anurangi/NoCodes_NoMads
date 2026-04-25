from typing import List
from observe.collectors.mock_data import generate_mock_logs
from observe.models.incident import create_incident, Incident

class LoggingCollector:
    def run(self) -> List[Incident]:
        logs = generate_mock_logs()
        incidents = []

        for log in logs:
            if "Error" in log:
                incidents.append(create_incident(
                    "HIGH", "logging", "Error in logs", log,
                    {"service": "app"}, {"logs": [log]}
                ))
            elif "Warning" in log:
                incidents.append(create_incident(
                    "MEDIUM", "logging", "Warning in logs", log,
                    {"service": "app"}, {"logs": [log]}
                ))

        return incidents
