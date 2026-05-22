from typing import Any, Dict, List

from a2a.core.artifact import Artifact
from a2a.core.task import TaskState


def parse_artifact_data(artifact: Dict[str, Any]) -> Dict[str, Any]:

    parts = artifact.get("parts", [])

    for part in parts:

        if part.get("data"):

            return part["data"]

    return {}


def format_task_viewer(tasks: List[TaskState]) -> List[Dict[str, Any]]:

    return [task.to_dict() for task in tasks]


def format_agent_cards(cards: List[Dict[str, Any]]) -> List[Dict[str, Any]]:

    formatted = []

    for card in cards:

        formatted.append(
            {
                "agentId": card.get("agentId", ""),
                "name": card.get("name", ""),
                "status": card.get("status", "online"),
                "skills": card.get("skills", []),
                "endpoint": card.get("url", ""),
                "streaming": card.get(
                    "capabilities",
                    {},
                ).get("streaming", True),
                "projectName": card.get("projectName", ""),
                "activeRepos": card.get("activeRepos", []),
                "planeUuid": card.get("planeUuid", ""),
            }
        )

    return formatted


def build_a2a_response_envelope(
    core_response: Dict[str, Any],
    observability: Dict[str, Any],
    tasks: List[Dict[str, Any]],
    agent_cards: List[Dict[str, Any]],
) -> Dict[str, Any]:

    envelope = dict(core_response)

    from scripts.backend.project_config.refresh_manager import (
        get_refresh_manager,
    )

    envelope["a2a"] = {
        **observability,
        "tasks": tasks,
        "agent_cards": agent_cards,
        "project_events": get_refresh_manager().get_events()[-10:],
    }

    if core_response.get("graphrag"):

        envelope["graphrag"] = core_response["graphrag"]

    elif core_response.get("graph_context"):

        envelope["graphrag"] = core_response["graph_context"]

    return envelope
