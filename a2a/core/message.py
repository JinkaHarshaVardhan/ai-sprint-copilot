from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from a2a.core.part import Part


@dataclass
class A2AMessage:

    role: str

    parts: List[Part] = field(default_factory=list)

    message_id: Optional[str] = None

    context_id: Optional[str] = None

    metadata: Dict[str, Any] = field(default_factory=dict)

    def text(self) -> str:

        texts = [
            part.text
            for part in self.parts
            if part.text
        ]

        return "\n".join(texts)

    def to_dict(self) -> Dict[str, Any]:

        return {
            "role": self.role,
            "parts": [part.to_dict() for part in self.parts],
            "messageId": self.message_id,
            "contextId": self.context_id,
            "metadata": self.metadata,
        }

    @classmethod
    def from_text(
        cls,
        role: str,
        text: str,
        **kwargs
    ) -> "A2AMessage":

        return cls(
            role=role,
            parts=[Part(text=text)],
            **kwargs
        )
