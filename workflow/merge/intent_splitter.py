import re

from scripts.agents.chat.chat_router import (
    INTENT_REACT,
    INTENT_RISK,
    INTENT_STANDUP,
    INTENT_SUMMARY,
    detect_intent,
)


def detect_multi_intents(message: str) -> list:

    normalized = message.lower().strip()

    if not _is_multi_intent_query(normalized):

        return [detect_intent(message)]

    intents = []

    if _has_status_signal(normalized):

        _add_intent(intents, INTENT_SUMMARY)

    if _has_standup_signal(normalized):

        _add_intent(intents, INTENT_STANDUP)

    if _has_tasks_signal(normalized):

        _add_intent(intents, INTENT_REACT)

    if _has_activity_signal(normalized):

        _add_intent(intents, INTENT_REACT)

    if _has_risk_signal(normalized):

        _add_intent(intents, INTENT_RISK)

    if len(intents) >= 2:

        return intents

    return [detect_intent(message)]


def _add_intent(intents: list, intent: str):

    if intent not in intents:

        intents.append(intent)


def _is_multi_intent_query(normalized: str) -> bool:

    if " and " in normalized or " plus " in normalized:

        return True

    return _is_compound_query(normalized)


def _is_compound_query(normalized: str) -> bool:

    compound_phrases = (
        "status and risk",
        "sprint status and risk",
        "summary and standup",
        "standup and task",
        "standup and remain",
        "generate standup and remaining tasks",
        "risk and task",
        "risk and remain",
        "activity and blocker",
        "blocker and activity",
        "status plus risk",
        "status plus blockers",
        "summary plus standup",
    )

    return any(
        phrase in normalized
        for phrase in compound_phrases
    )


def _has_status_signal(normalized: str) -> bool:

    if re.search(r"\bstatus\b", normalized):

        return True

    signals = (
        "sprint status",
        "sprint progress",
        "sprint going",
        "show sprint",
        "summary",
    )

    return any(signal in normalized for signal in signals)


def _has_risk_signal(normalized: str) -> bool:

    if re.search(r"\brisks?\b", normalized):

        return True

    if re.search(r"\bblockers?\b", normalized):

        return True

    return "sprint issue" in normalized or "sprint issues" in normalized


def _has_standup_signal(normalized: str) -> bool:

    return (
        "standup" in normalized
        or "stand up" in normalized
        or "daily update" in normalized
    )


def _has_tasks_signal(normalized: str) -> bool:

    task_patterns = (
        r"\bremaining tasks\b",
        r"\bremaining task\b",
        r"\bremaining work\b",
        r"\btasks remain\b",
        r"\btask remain\b",
        r"\bpending work\b",
        r"\bwhat remains\b",
        r"\btodo\b",
    )

    for pattern in task_patterns:

        if re.search(pattern, normalized):

            return True

    return False


def _has_activity_signal(normalized: str) -> bool:

    signals = (
        "who worked",
        "team activity",
        "developer activity",
        "worked yesterday",
    )

    return any(signal in normalized for signal in signals)
