from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List


MAX_HISTORY_ITEMS = 10


@dataclass
class MemoryItem:

    message: str

    intent: str

    response: str

    timestamp: str

    @classmethod
    def create(
        cls,
        message: str,
        intent: str,
        response: str
    ):

        return cls(
            message=message,
            intent=intent,
            response=response,
            timestamp=datetime.now(
                timezone.utc
            ).isoformat()
        )

    def to_dict(self) -> Dict[str, Any]:

        return asdict(self)


class SessionMemory:

    def __init__(self, max_items: int = MAX_HISTORY_ITEMS):

        self._max_items = max_items

        self._items: List[MemoryItem] = []

    def add(self, item: MemoryItem):

        self._items.append(item)

        self._trim()

    def get_items(self) -> List[MemoryItem]:

        return list(self._items)

    def clear(self):

        self._items = []

    def count(self) -> int:

        return len(self._items)

    def last(self) -> MemoryItem | None:

        if not self._items:

            return None

        return self._items[-1]

    def _trim(self):

        overflow = len(self._items) - self._max_items

        if overflow > 0:

            self._items = self._items[overflow:]
