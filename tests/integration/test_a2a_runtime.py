from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from a2a.core.a2a_client import A2AClient
from a2a.core.message import A2AMessage
from a2a.core.task import TaskStatus
from scripts.backend.app import app
from scripts.memory.memory_manager import reset_memory_manager

client = TestClient(app)

SUMMARY_OUTPUT = {
    "sprint_health": "GOOD",
    "completed_work": [],
    "in_progress_tasks": [],
    "pending_tasks": [],
    "blockers": [],
    "narrative": "Sprint is healthy.",
    "recommendations": "Keep momentum.",
}


@pytest.fixture(autouse=True)
def isolated_memory():

    reset_memory_manager(max_items=10)

    yield

    reset_memory_manager(max_items=10)


@patch(
    "a2a.agents.handlers.generate_summary",
    return_value=SUMMARY_OUTPUT,
)
def test_a2a_send_message_runtime(mock_summary):

    response = client.post(
        "/a2a/agents/summary/send",
        json={"message": "What is sprint status?"},
        params={"mode": "rule"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["task"]["status"] == TaskStatus.COMPLETED.value

    assert data["task"]["taskId"]

    assert data["task"]["contextId"]

    assert data["artifact"]["artifactId"]

    assert data["result"]["intent"] == "summary"

    mock_summary.assert_called_once()


@patch(
    "a2a.agents.handlers.generate_summary",
    return_value=SUMMARY_OUTPUT,
)
def test_a2a_client_task_lifecycle(mock_summary):

    client_a2a = A2AClient()

    response = client_a2a.send_message(
        "summary",
        A2AMessage.from_text("user", "status?"),
        payload={"mode": "rule"},
    )

    assert response["task"]["status"] == "COMPLETED"

    assert response["artifact"]["parts"][0]["data"]["intent"] == "summary"

    mock_summary.assert_called_once()


def test_router_handler_returns_intents():

    response = client.post(
        "/a2a/agents/router/send",
        json={"message": "What is sprint status and risks?"},
    )

    assert response.status_code == 200

    result = response.json()["result"]

    assert "summary" in result["intents"]

    assert "risk" in result["intents"]

    assert result["merged"] is True


@patch(
    "a2a.core.a2a_client.run_agent_handler",
    side_effect=ValueError("agent boom"),
)
def test_a2a_send_message_failure(mock_handler):

    with pytest.raises(ValueError):

        A2AClient().send_message(
            "summary",
            A2AMessage.from_text("user", "fail"),
        )

    mock_handler.assert_called_once()
