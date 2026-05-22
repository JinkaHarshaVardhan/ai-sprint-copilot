from typing import Any, Dict, List

from scripts.agents.chat.chat_router import (
    INTENT_REACT,
    INTENT_RISK,
    INTENT_STANDUP,
    INTENT_SUMMARY,
    detect_intent,
)
from scripts.backend.project_config.project_context import ProjectContext
from workflow.merge.intent_splitter import detect_multi_intents


def route_with_project(
    message: str,
    project: ProjectContext,
) -> Dict[str, Any]:

    normalized = message.lower().strip()

    if _is_sprint_history_query(normalized):

        return {
            "intents": [INTENT_SUMMARY],
            "route": INTENT_SUMMARY,
            "merged": False,
            "project_scope": "plane",
            "plane_uuid": project.plane_uuid,
        }

    if _is_github_blockers_query(normalized):

        return {
            "intents": [INTENT_RISK],
            "route": INTENT_RISK,
            "merged": False,
            "project_scope": "github",
            "repos": list(project.repos),
        }

    if _is_today_changes_query(normalized):

        return {
            "intents": [INTENT_REACT],
            "route": INTENT_REACT,
            "merged": False,
            "project_scope": "github",
            "repos": list(project.repos),
            "scan_mode": "today",
        }

    intents = detect_multi_intents(message)

    return {
        "intents": intents,
        "route": intents[0] if intents else INTENT_REACT,
        "merged": len(intents) > 1,
        "project_scope": "default",
        "repos": list(project.repos),
        "plane_uuid": project.plane_uuid,
    }


def _is_sprint_history_query(normalized: str) -> bool:

    phrases = (
        "what happened in this sprint",
        "what happened this sprint",
        "sprint history",
        "sprint activity in plane",
    )

    return any(phrase in normalized for phrase in phrases)


def _is_github_blockers_query(normalized: str) -> bool:

    phrases = (
        "show github blockers",
        "github blockers",
        "github blocker",
        "pr blockers",
    )

    return any(phrase in normalized for phrase in phrases)


def _is_today_changes_query(normalized: str) -> bool:

    phrases = (
        "what changed today",
        "changes today",
        "today's changes",
        "todays changes",
    )

    return any(phrase in normalized for phrase in phrases)
