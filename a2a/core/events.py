from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, Optional
from uuid import uuid4


class EventType(str, Enum):

    SEND_MESSAGE = "SendMessage"

    TASK_WORKING = "TaskWorking"

    TASK_COMPLETED = "TaskCompleted"

    TASK_FAILED = "TaskFailed"

    ARTIFACT_UPDATE = "ArtifactUpdate"

    STREAM_CHUNK = "StreamChunk"

    ROUTER_ROUTE = "RouterRoute"

    FLOW_EDGE = "FlowEdge"

    GRAPH_AGENT_CALLED = "GraphAgentCalled"

    GRAPH_LOCAL = "LocalRetrieval"

    GRAPH_GLOBAL = "GlobalRetrieval"

    GRAPH_DRIFT = "DRIFTTraversal"

    GRAPH_COMMUNITY_MERGE = "CommunityMerge"


@dataclass
class A2AEvent:

    event_type: EventType

    agent_id: str = ""

    message: str = ""

    task_id: Optional[str] = None

    context_id: Optional[str] = None

    artifact_id: Optional[str] = None

    status: Optional[str] = None

    metadata: Dict[str, Any] = field(default_factory=dict)

    event_id: str = field(default_factory=lambda: str(uuid4()))

    timestamp: str = field(
        default_factory=lambda: datetime.now(
            timezone.utc
        ).strftime("%H:%M")
    )

    def to_dict(self) -> Dict[str, Any]:

        return {
            "eventId": self.event_id,
            "type": self.event_type.value,
            "agentId": self.agent_id,
            "message": self.message,
            "taskId": self.task_id,
            "contextId": self.context_id,
            "artifactId": self.artifact_id,
            "status": self.status,
            "timestamp": self.timestamp,
            "metadata": self.metadata,
        }

    def to_log_line(self) -> str:

        parts = [self.timestamp, self.agent_id or "system"]

        if self.event_type == EventType.SEND_MESSAGE:

            parts.append(f"→ SendMessage")

        elif self.event_type == EventType.ARTIFACT_UPDATE:

            parts.append("→ ArtifactUpdate")

        elif self.event_type == EventType.FLOW_EDGE:

            parts.append(self.message)

        elif self.event_type.value.startswith("Graph"):

            parts.append(self.event_type.value)

            if self.message:

                parts.append(self.message)

        else:

            parts.append(f"→ {self.event_type.value}")

        if self.status:

            parts.append(self.status)

        if self.task_id:

            parts.append(f"task={self.task_id[:8]}")

        return " ".join(parts)
