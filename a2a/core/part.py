from dataclasses import dataclass, field
from typing import Any, Dict, Optional


@dataclass
class Part:

    kind: str = "text"

    text: str = ""

    data: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:

        payload = {
            "kind": self.kind,
            "text": self.text,
        }

        if self.data is not None:

            payload["data"] = self.data

        return payload

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Part":

        return cls(
            kind=data.get("kind", "text"),
            text=data.get("text", ""),
            data=data.get("data"),
        )
