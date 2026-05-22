"""Wrap existing agents — no business logic rewrites."""

from typing import Any, Callable, Dict

from scripts.agents.chat.chat_agent import (
    _normalize_agent_output,
    format_chat_response,
)
from scripts.agents.react.llm_react import enhance_react
from scripts.agents.react.react_agent import run_react
from scripts.agents.risk.llm_risk import enhance_risk
from scripts.agents.risk.risk_agent import generate_risk
from scripts.agents.standup.llm_standup import enhance_standup
from scripts.agents.standup.standup_agent import generate_standup
from scripts.agents.summary.llm_summary import enhance_summary
from scripts.agents.summary.summary_agent import generate_summary
from scripts.integrations.llm.llm_client import is_ollama_available
from scripts.memory.memory_manager import get_memory_manager
from scripts.backend.services.github_service import (
    get_commits,
    get_contributors,
    get_pull_requests,
)
from scripts.backend.services.plane_service import get_tasks
from scripts.backend.project_config.dynamic_router import route_with_project
from scripts.backend.project_config.project_context import get_project_context
from workflow.merge.intent_splitter import detect_multi_intents
from workflow.merge.merge_manager import MergeManager
from a2a.agents.graph_handler import handle_graph


def _maybe_enhance(intent: str, rule_output, mode: str, enhance_fn):

    if mode != "llm" or not is_ollama_available():

        return _normalize_agent_output(rule_output)

    try:

        if intent == "standup" and isinstance(rule_output, list):

            return _normalize_agent_output(
                enhance_fn(rule_output)
            )

        return _normalize_agent_output(
            enhance_fn(rule_output)
        )

    except Exception:

        return _normalize_agent_output(rule_output)


def handle_router(payload: Dict[str, Any]) -> Dict[str, Any]:

    message = payload.get("message", "")

    project = get_project_context()

    routed = route_with_project(message, project)

    return {
        **routed,
        "project": project.name,
        "repos": list(project.repos),
        "plane_uuid": project.plane_uuid,
    }


def handle_summary(payload: Dict[str, Any]) -> Dict[str, Any]:

    mode = payload.get("mode", "llm")

    rule_output = generate_summary()

    output = _maybe_enhance(
        "summary",
        rule_output,
        mode,
        enhance_summary,
    )

    return format_chat_response("summary", output)


def handle_standup(payload: Dict[str, Any]) -> Dict[str, Any]:

    mode = payload.get("mode", "llm")

    rule_output = generate_standup()

    output = _maybe_enhance(
        "standup",
        rule_output,
        mode,
        enhance_standup,
    )

    return format_chat_response("standup", output)


def handle_risk(payload: Dict[str, Any]) -> Dict[str, Any]:

    mode = payload.get("mode", "llm")

    rule_output = generate_risk()

    output = _maybe_enhance(
        "risk",
        rule_output,
        mode,
        enhance_risk,
    )

    return format_chat_response("risk", output)


def handle_react(payload: Dict[str, Any]) -> Dict[str, Any]:

    mode = payload.get("mode", "llm")

    message = payload.get("message", "")

    context = payload.get("history_context", "")

    react_message = message

    if context:

        react_message = (
            f"{context}\n\nCurrent question: {message}"
        )

    rule_output = run_react(react_message)

    if mode == "llm" and is_ollama_available():

        try:

            output = enhance_react(rule_output)

        except Exception:

            output = rule_output

    else:

        output = rule_output

    return format_chat_response("react", output)


def handle_memory(payload: Dict[str, Any]) -> Dict[str, Any]:

    manager = get_memory_manager()

    return {
        "history": manager.get_history(),
        "count": manager.count(),
        "resolved_message": manager.resolve_message(
            payload.get("message", "")
        ),
    }


def handle_github(payload: Dict[str, Any]) -> Dict[str, Any]:

    project = get_project_context()

    return {
        "project": project.name,
        "repos": list(project.repos),
        "commits": get_commits(),
        "pull_requests": get_pull_requests(),
        "contributors": get_contributors(),
    }


def handle_plane(payload: Dict[str, Any]) -> Dict[str, Any]:

    project = get_project_context()

    return {
        "project": project.name,
        "plane_uuid": project.plane_uuid,
        "workspace": project.workspace,
        "tasks": get_tasks(),
    }


def handle_merge(payload: Dict[str, Any]) -> Dict[str, Any]:

    message = payload.get("message", "")

    mode = payload.get("mode", "llm")

    intents = payload.get("intents") or detect_multi_intents(
        message
    )

    history_context = payload.get("history_context", "")

    return MergeManager().execute(
        message=message,
        mode=mode,
        intents=intents,
        history_context=history_context,
        original_message=payload.get(
            "original_message",
            message
        ),
    )


AGENT_HANDLERS: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {
    "router": handle_router,
    "summary": handle_summary,
    "standup": handle_standup,
    "risk": handle_risk,
    "react": handle_react,
    "memory": handle_memory,
    "github": handle_github,
    "plane": handle_plane,
    "merge": handle_merge,
    "graph": handle_graph,
}


def run_agent_handler(
    agent_id: str,
    payload: Dict[str, Any]
) -> Dict[str, Any]:

    handler = AGENT_HANDLERS.get(agent_id)

    if handler is None:

        raise ValueError(f"Unknown agent: {agent_id}")

    enriched = dict(payload)

    project = get_project_context()

    enriched.setdefault("project_context", project.to_dict())

    return handler(enriched)
