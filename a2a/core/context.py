from dataclasses import dataclass, field
from typing import Any, Dict, List
from uuid import uuid4


@dataclass
class A2AContext:

    context_id: str = field(default_factory=lambda: str(uuid4()))

    session_id: str = field(default_factory=lambda: str(uuid4()))

    history: List[Dict[str, Any]] = field(default_factory=list)

    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:

        return {
            "contextId": self.context_id,
            "sessionId": self.session_id,
            "history": self.history,
            "metadata": self.metadata,
        }
