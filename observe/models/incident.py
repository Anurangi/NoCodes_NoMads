from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List, Dict, Any
import uuid

@dataclass
class Incident:
    incident_id: str
    timestamp: str
    severity: str
    source: str
    summary: str
    description: str
    resource: Dict[str, Any]
    signals: Dict[str, List[Any]]
    context: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self):
        return asdict(self)

def create_incident(severity, source, summary, description, resource, signals, context=None):
    return Incident(
        incident_id=str(uuid.uuid4()),
        timestamp=datetime.utcnow().isoformat(),
        severity=severity,
        source=source,
        summary=summary,
        description=description,
        resource=resource,
        signals=signals,
        context=context or {}
    )
