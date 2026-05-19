from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from scripts.agents.chat.chat_router import (
    INTENT_REACT,
    INTENT_RISK,
    INTENT_SUMMARY,
)
from scripts.backend.app import app
from scripts.memory.memory_manager import (
    get_memory_manager,
    reset_memory_manager,
)
from workflow.langgraph.graph_builder import reset_graph

client = TestClient(app)

SUMMARY_RESULT = {
    "sprint_health": "GOOD",
    "completed_work": ["Task A"],
    "in_progress_tasks": [],
    "pending_tasks": [],
    "blockers": [],
    "narrative": "Sprint is healthy.",
}

RISK_RESULT = {
    "intent": INTENT_RISK,
    "response": "Low risk sprint",
    "trace": [],
    "risk_level": "LOW",
    "alerts": [],
}


@pytest.fixture(autouse=True)
def isolated_memory():

    reset_memory_manager(max_items=10)

    reset_graph()

    yield

    reset_memory_manager(max_items=10)

    reset_graph()


def test_memory_history_empty():

    response = client.get("/memory/history")

    assert response.status_code == 200

    assert response.json() == []


def test_memory_clear():

    manager = get_memory_manager()

    manager.add_turn(
        "What is sprint status?",
        INTENT_SUMMARY,
        "Sprint is healthy."
    )

    response = client.delete("/memory/clear")

    assert response.status_code == 200

    assert response.json()["cleared"] is True
    assert response.json()["count"] == 0

    assert client.get("/memory/history").json() == []


@patch(
    "workflow.langgraph.nodes.generate_summary",
    return_value=SUMMARY_RESULT
)
def test_post_memory_stores_turn(mock_generate_summary):

    response = client.post(
        "/memory",
        json={
            "message": "What is sprint status?"
        },
        params={
            "mode": "rule"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["stored"] is True
    assert data["intent"] == INTENT_SUMMARY
    assert len(data["history"]) == 1
    assert data["history"][0]["message"] == "What is sprint status?"
    assert data["history"][0]["intent"] == INTENT_SUMMARY
    assert data["history"][0]["response"] == "Sprint is healthy."
    assert "timestamp" in data["history"][0]

    history = client.get("/memory/history").json()

    assert len(history) == 1
    assert history[0]["message"] == "What is sprint status?"

    mock_generate_summary.assert_called_once()


def test_memory_overflow_fifo():

    manager = get_memory_manager()

    for index in range(11):

        manager.add_turn(
            f"message-{index}",
            INTENT_SUMMARY,
            f"response-{index}"
        )

    history = manager.get_history()

    assert len(history) == 10

    assert history[0]["message"] == "message-1"
    assert history[-1]["message"] == "message-10"


@patch(
    "workflow.langgraph.nodes.generate_risk",
    return_value=RISK_RESULT
)
@patch(
    "workflow.langgraph.nodes.generate_summary",
    return_value=SUMMARY_RESULT
)
def test_chat_follow_up_show_risks_too(
    mock_generate_summary,
    mock_generate_risk
):

    first = client.post(
        "/chat",
        json={
            "message": "What is sprint status?"
        },
        params={
            "mode": "rule"
        }
    )

    assert first.status_code == 200

    assert first.json()["intent"] == INTENT_SUMMARY

    second = client.post(
        "/chat",
        json={
            "message": "show risks too"
        },
        params={
            "mode": "rule"
        }
    )

    assert second.status_code == 200

    assert second.json()["intent"] == INTENT_RISK

    assert len(second.json()["history"]) == 2

    mock_generate_summary.assert_called_once()
    mock_generate_risk.assert_called_once()


@patch(
    "workflow.langgraph.nodes.generate_summary",
    return_value=SUMMARY_RESULT
)
def test_chat_follow_up_continue(mock_generate_summary):

    client.post(
        "/chat",
        json={
            "message": "What is sprint status?"
        },
        params={
            "mode": "rule"
        }
    )

    response = client.post(
        "/chat",
        json={
            "message": "continue"
        },
        params={
            "mode": "rule"
        }
    )

    assert response.status_code == 200

    assert response.json()["intent"] == INTENT_SUMMARY

    assert mock_generate_summary.call_count == 2


@patch(
    "workflow.langgraph.nodes.enhance_react",
    return_value={
        "intent": INTENT_REACT,
        "response": "Fallback help text",
        "trace": [{"thought": "Question not recognized."}],
        "answer": "Fallback help text",
    }
)
@patch(
    "workflow.langgraph.nodes.run_react",
    return_value={
        "trace": [{"thought": "Question not recognized."}],
        "answer": "Fallback help text",
    }
)
@patch(
    "workflow.langgraph.nodes.is_ollama_available",
    return_value=False
)
def test_chat_includes_history_context(
    mock_ollama,
    mock_run_react,
    mock_enhance_react
):

    with patch(
        "workflow.langgraph.nodes.generate_summary",
        return_value=SUMMARY_RESULT
    ):

        client.post(
            "/chat",
            json={
                "message": "What is sprint status?"
            },
            params={
                "mode": "rule"
            }
        )

    response = client.post(
        "/chat",
        json={
            "message": "Tell me about quantum physics"
        },
        params={
            "mode": "rule"
        }
    )

    assert response.status_code == 200

    assert len(response.json()["history"]) == 2

    react_call_message = mock_run_react.call_args[0][0]

    assert "What is sprint status?" in react_call_message
    assert "Sprint is healthy." in react_call_message
