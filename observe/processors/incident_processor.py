from typing import List
from observe.models.incident import Incident

class IncidentProcessor:
    def process(self, all_incidents: List[Incident]) -> List[Incident]:
        unique = {}
        for inc in all_incidents:
            key = inc.description
            if key not in unique:
                unique[key] = inc
        return list(unique.values())
