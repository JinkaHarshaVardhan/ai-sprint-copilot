from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, Optional
from uuid import uuid4


class TaskStatus(str, Enum):

    WORKING = "WORKING"

    COMPLETED = "COMPLETED"

    FAILED = "FAILED"


@dataclass
class TaskState:

    task_id: str = field(default_factory=lambda: str(uuid4()))

    context_id: str = ""

    agent_id: str = ""

    status: TaskStatus = TaskStatus.WORKING

    artifact_id: Optional[str] = None

    message_id: Optional[str] = None

    error: Optional[str] = None

    created_at: str = field(
        default_factory=lambda: datetime.now(
            timezone.utc
        ).isoformat()
    )

    updated_at: str = field(
        default_factory=lambda: datetime.now(
            timezone.utc
        ).isoformat()
    )

    metadata: Dict[str, Any] = field(default_factory=dict)

    def touch(self, status: Optional[TaskStatus] = None):

        if status is not None:

            self.status = status

        self.updated_at = datetime.now(
            timezone.utc
        ).isoformat()

    def to_dict(self) -> Dict[str, Any]:

        return {
            "taskId": self.task_id,
            "contextId": self.context_id,
            "agentId": self.agent_id,
            "status": self.status.value,
            "artifactId": self.artifact_id,
            "messageId": self.message_id,
            "error": self.error,
            "createdAt": self.created_at,
            "updatedAt": self.updated_at,
            "metadata": self.metadata,
        }
