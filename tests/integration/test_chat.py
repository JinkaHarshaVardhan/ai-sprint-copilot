from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from scripts.agents.chat.chat_router import (
    INTENT_REACT,
    INTENT_RISK,
    INTENT_STANDUP,
    INTENT_SUMMARY,
    detect_intent,
)
from scripts.backend.app import app
from scripts.memory.memory_manager import reset_memory_manager
from workflow.langgraph.graph_builder import reset_graph

client = TestClient(app)


@pytest.fixture(autouse=True)
def isolated_memory():

    reset_memory_manager(max_items=10)

    reset_graph()

    yield

    reset_memory_manager(max_items=10)

    reset_graph()

SUMMARY_OUTPUT = {
    "sprint_health": "GOOD",
    "completed_work": ["Task A"],
    "in_progress_tasks": [],
    "pending_tasks": [],
    "blockers": [],
    "narrative": "Sprint is healthy.",
    "recommendations": "Keep momentum."
}

STANDUP_OUTPUT = {
    "standups": [
        {
            "developer": "dev1",
            "yesterday": ["Fixed bug"],
            "today": ["API work"],
            "blockers": []
        }
    ],
    "narrative": "Team is progressing well.",
    "recommendations": "Sync on blockers."
}

RISK_OUTPUT = {
    "risk_level": "LOW",
    "alerts": [],
    "risk_explanation": "Low risk sprint",
    "recommendations": "Continue monitoring."
}

REACT_OUTPUT = {
    "trace": [
        {"thought": "Need tasks"},
        {"action": "get_tasks"},
        {"observation": "3 pending"}
    ],
    "answer": "Dark theme support",
    "rule_answer": "Dark theme support",
    "narrative": "Several tasks remain.",
    "recommendations": "Prioritize pending work."
}


def test_detect_intent_routing():

    assert detect_intent(
        "What is sprint status?"
    ) == INTENT_SUMMARY

    assert detect_intent(
        "Any risks?"
    ) == INTENT_RISK

    assert detect_intent(
        "Generate standup"
    ) == INTENT_STANDUP

    assert detect_intent(
        "What tasks remain?"
    ) == INTENT_REACT

    assert detect_intent(
        "Who worked yesterday?"
    ) == INTENT_REACT

    assert detect_intent(
        "Tell me about quantum physics"
    ) == INTENT_REACT


@patch(
    "workflow.langgraph.nodes.generate_summary",
    return_value=SUMMARY_OUTPUT
)
def test_chat_status_query(mock_generate_summary):

    response = client.post(
        "/chat",
        json={
            "message": "What is sprint status?"
        },
        params={
            "mode": "rule"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["intent"] == INTENT_SUMMARY
    assert data["response"] == "Sprint is healthy."
    assert data["sprint_health"] == "GOOD"
    assert data["narrative"] == "Sprint is healthy."
    assert data["recommendations"] == "Keep momentum."
    assert data["trace"] == []

    mock_generate_summary.assert_called_once()


@patch(
    "workflow.langgraph.nodes.generate_risk",
    return_value=RISK_OUTPUT
)
def test_chat_risk_query(mock_generate_risk):

    response = client.post(
        "/chat",
        json={
            "message": "Any risks?"
        },
        params={
            "mode": "rule"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["intent"] == INTENT_RISK
    assert data["response"] == "Low risk sprint"
    assert data["risk_level"] == "LOW"
    assert data["alerts"] == []
    assert data["recommendations"] == "Continue monitoring."

    mock_generate_risk.assert_called_once()


@patch(
    "workflow.langgraph.nodes.is_ollama_available",
    return_value=True
)
@patch(
    "workflow.langgraph.nodes.enhance_standup",
    return_value=STANDUP_OUTPUT
)
@patch(
    "workflow.langgraph.nodes.generate_standup",
    return_value=STANDUP_OUTPUT["standups"]
)
def test_chat_standup_query(
    mock_generate_standup,
    mock_enhance_standup,
    mock_ollama_available
):

    response = client.post(
        "/chat",
        json={
            "message": "Generate standup"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["intent"] == INTENT_STANDUP
    assert data["response"] == "Team is progressing well."
    assert len(data["standups"]) == 1
    assert data["narrative"] == "Team is progressing well."

    mock_generate_standup.assert_called_once()
    mock_enhance_standup.assert_called_once()
    mock_ollama_available.assert_called_once()


@patch(
    "workflow.langgraph.nodes.is_ollama_available",
    return_value=True
)
@patch(
    "workflow.langgraph.nodes.enhance_react",
    return_value=REACT_OUTPUT
)
@patch(
    "workflow.langgraph.nodes.run_react",
    return_value=REACT_OUTPUT
)
def test_chat_task_query(
    mock_run_react,
    mock_enhance_react,
    mock_ollama_available
):

    response = client.post(
        "/chat",
        json={
            "message": "What tasks remain?"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["intent"] == INTENT_REACT
    assert data["response"] == "Dark theme support"
    assert len(data["trace"]) == 3
    assert data["trace"][1]["action"] == "get_tasks"
    assert data["narrative"] == "Several tasks remain."

    mock_run_react.assert_called_once_with(
        "What tasks remain?"
    )
    mock_enhance_react.assert_called_once()


@patch(
    "workflow.langgraph.nodes.is_ollama_available",
    return_value=True
)
@patch(
    "workflow.langgraph.nodes.enhance_react",
    return_value={
        **REACT_OUTPUT,
        "answer": (
            "I can answer: sprint status, risks, "
            "who worked yesterday, or what tasks remain."
        ),
        "trace": [
            {
                "thought": "Question not recognized."
            }
        ]
    }
)
@patch(
    "workflow.langgraph.nodes.run_react",
    return_value={
        "trace": [
            {
                "thought": "Question not recognized."
            }
        ],
        "answer": (
            "I can answer: sprint status, risks, "
            "who worked yesterday, or what tasks remain."
        )
    }
)
def test_chat_fallback_query(
    mock_run_react,
    mock_enhance_react,
    mock_ollama_available
):

    message = "Tell me about quantum physics"

    response = client.post(
        "/chat",
        json={
            "message": message
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["intent"] == INTENT_REACT
    assert "sprint status" in data["response"]
    assert data["trace"][0]["thought"] == "Question not recognized."

    mock_run_react.assert_called_once_with(message)
    mock_enhance_react.assert_called_once()
