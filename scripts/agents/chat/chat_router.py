INTENT_SUMMARY = "summary"

INTENT_STANDUP = "standup"

INTENT_RISK = "risk"

INTENT_REACT = "react"


def _normalize(message):

    return message.lower().strip()


def detect_intent(message):

    normalized = _normalize(message)

    if _is_summary_intent(normalized):

        return INTENT_SUMMARY

    if _is_standup_intent(normalized):

        return INTENT_STANDUP

    if _is_risk_intent(normalized):

        return INTENT_RISK

    if _is_task_intent(normalized):

        return INTENT_REACT

    if _is_activity_intent(normalized):

        return INTENT_REACT

    return INTENT_REACT


def _is_summary_intent(normalized):

    summary_phrases = (
        "sprint status",
        "sprint progress",
        "how is sprint",
        "how's sprint",
        "how is the sprint",
        "show sprint",
        "sprint going",
    )

    return any(
        phrase in normalized
        for phrase in summary_phrases
    )


def _is_standup_intent(normalized):

    standup_phrases = (
        "standup",
        "stand up",
        "daily update",
        "what did team do yesterday",
        "what did the team do yesterday",
    )

    return any(
        phrase in normalized
        for phrase in standup_phrases
    )


def _is_risk_intent(normalized):

    risk_phrases = (
        "risk",
        "blocker",
        "sprint issue",
        "sprint issues",
    )

    return any(
        phrase in normalized
        for phrase in risk_phrases
    )


def _is_task_intent(normalized):

    task_phrases = (
        "tasks remain",
        "task remain",
        "remaining task",
        "remaining tasks",
        "pending work",
        "what remains",
        "what tasks remain",
    )

    return any(
        phrase in normalized
        for phrase in task_phrases
    )


def _is_activity_intent(normalized):

    activity_phrases = (
        "who worked yesterday",
        "who worked",
        "developer activity",
    )

    return any(
        phrase in normalized
        for phrase in activity_phrases
    )
