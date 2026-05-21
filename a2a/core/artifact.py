from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List
from uuid import uuid4

from a2a.core.part import Part


@dataclass
class Artifact:

    artifact_id: str = field(default_factory=lambda: str(uuid4()))

    task_id: str = ""

    agent_id: str = ""

    parts: List[Part] = field(default_factory=list)

    metadata: Dict[str, Any] = field(default_factory=dict)

    created_at: str = field(
        default_factory=lambda: datetime.now(
            timezone.utc
        ).isoformat()
    )

    def to_dict(self) -> Dict[str, Any]:

        return {
            "artifactId": self.artifact_id,
            "taskId": self.task_id,
            "agentId": self.agent_id,
            "parts": [part.to_dict() for part in self.parts],
            "metadata": self.metadata,
            "createdAt": self.created_at,
        }

    def data(self) -> Dict[str, Any]:

        for part in self.parts:

            if part.data:

                return part.data

        return {}
