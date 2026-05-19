from typing import Any, Dict, List

from scripts.agents.chat.chat_router import (
    INTENT_REACT,
    INTENT_RISK,
    INTENT_STANDUP,
    INTENT_SUMMARY,
)
from scripts.memory.session_memory import (
    MAX_HISTORY_ITEMS,
    MemoryItem,
    SessionMemory,
)

CONTINUE_PHRASES = frozenset({
    "continue",
    "go on",
    "tell me more",
    "more",
    "keep going",
})

INTENT_DEFAULT_QUERY = {
    INTENT_SUMMARY: "What is sprint status?",
    INTENT_STANDUP: "Generate standup",
    INTENT_RISK: "Any risks?",
    INTENT_REACT: "What tasks remain?",
}


class MemoryManager:

    def __init__(self, max_items: int = MAX_HISTORY_ITEMS):

        self._session = SessionMemory(max_items=max_items)

    def add_turn(
        self,
        message: str,
        intent: str,
        response: str
    ) -> MemoryItem:

        item = MemoryItem.create(
            message=message,
            intent=intent,
            response=response
        )

        self._session.add(item)

        return item

    def get_history(self) -> List[Dict[str, Any]]:

        return [
            item.to_dict()
            for item in self._session.get_items()
        ]

    def get_history_messages(self) -> List[Dict[str, str]]:

        return [
            {
                "message": item.message
            }
            for item in self._session.get_items()
        ]

    def clear(self):

        self._session.clear()

    def count(self) -> int:

        return self._session.count()

    def resolve_message(self, message: str) -> str:

        history = self.get_history()

        if not history:

            return message

        normalized = message.lower().strip()

        last = history[-1]

        last_intent = last.get("intent", "")

        last_message = last.get("message", "")

        if normalized in CONTINUE_PHRASES:

            return (
                INTENT_DEFAULT_QUERY.get(last_intent)
                or last_message
            )

        if _is_additive_risk(normalized):

            return "Any risks?"

        if _is_additive_tasks(normalized):

            return "What tasks remain?"

        if _is_additive_standup(normalized):

            return "Generate standup"

        if _is_additive_summary(normalized):

            return "What is sprint status?"

        if _is_follow_up_reference(normalized):

            return _build_contextual_query(
                message,
                last_message,
                last_intent
            )

        return message

    def format_history_context(self) -> str:

        history = self.get_history()

        if not history:

            return ""

        lines = []

        for item in history:

            lines.append(
                f"User: {item['message']}"
            )

            lines.append(
                f"Assistant ({item['intent']}): {item['response']}"
            )

        return "\n".join(lines)


def _is_additive_risk(normalized: str) -> bool:

    if "risk" not in normalized:

        return False

    markers = (
        "too",
        "also",
        "as well",
        "additionally",
    )

    return any(marker in normalized for marker in markers)


def _is_additive_tasks(normalized: str) -> bool:

    if "task" not in normalized and "remain" not in normalized:

        return False

    markers = (
        "too",
        "also",
        "as well",
        "what about",
    )

    return any(marker in normalized for marker in markers)


def _is_additive_standup(normalized: str) -> bool:

    if "standup" not in normalized and "stand up" not in normalized:

        return False

    return "too" in normalized or "also" in normalized


def _is_additive_summary(normalized: str) -> bool:

    if "sprint" not in normalized and "status" not in normalized:

        return False

    return "too" in normalized or "also" in normalized


def _is_follow_up_reference(normalized: str) -> bool:

    follow_up_markers = (
        "what about",
        "how about",
        "and also",
        "same for",
        "that too",
    )

    return any(
        marker in normalized
        for marker in follow_up_markers
    )


def _build_contextual_query(
    message: str,
    last_message: str,
    last_intent: str
) -> str:

    return (
        f"{message} "
        f"(follow-up to: '{last_message}', "
        f"previous intent: {last_intent})"
    )


_memory_manager = MemoryManager()


def get_memory_manager() -> MemoryManager:

    return _memory_manager


def reset_memory_manager(max_items: int = MAX_HISTORY_ITEMS):

    global _memory_manager

    _memory_manager = MemoryManager(max_items=max_items)
