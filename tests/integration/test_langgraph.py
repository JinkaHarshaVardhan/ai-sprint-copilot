from unittest.mock import patch

import pytest

from scripts.agents.chat.chat_router import (
    INTENT_REACT,
    INTENT_RISK,
    INTENT_STANDUP,
    INTENT_SUMMARY,
)
from scripts.memory.memory_manager import (
    get_memory_manager,
    reset_memory_manager,
)
from workflow.langgraph.graph_builder import (
    reset_graph,
    run_chat_graph,
)

SUMMARY_RULE = {
    "sprint_health": "GOOD",
    "completed_work": ["Task A"],
    "in_progress_tasks": [],
    "pending_tasks": [],
    "blockers": [],
}

SUMMARY_LLM = {
    **SUMMARY_RULE,
    "narrative": "Sprint is healthy.",
    "recommendations": "Keep shipping.",
}

STANDUP_RULE = [
    {
        "developer": "dev1",
        "yesterday": ["Fixed bug"],
        "today": ["API work"],
        "blockers": [],
    }
]

STANDUP_LLM = {
    "standups": STANDUP_RULE,
    "narrative": "Team is on track.",
    "recommendations": "Review blockers.",
}

RISK_RULE = {
    "risk_level": "LOW",
    "alerts": [],
}

RISK_LLM = {
    **RISK_RULE,
    "risk_explanation": "Low risk sprint",
    "recommendations": "Monitor deadlines.",
}

REACT_RULE = {
    "trace": [
        {"thought": "Need tasks"},
        {"action": "get_tasks"},
        {"observation": "2 pending"},
    ],
    "answer": "Task A pending",
}

REACT_LLM = {
    **REACT_RULE,
    "rule_answer": "Task A pending",
    "narrative": "Two tasks pending.",
    "recommendations": "Prioritize work.",
    "answer": "Task A pending",
}


@pytest.fixture(autouse=True)
def isolated_session():

    reset_memory_manager(max_items=10)

    reset_graph()

    yield

    reset_memory_manager(max_items=10)

    reset_graph()


@patch(
    "workflow.langgraph.nodes.enhance_summary",
    return_value=SUMMARY_LLM
)
@patch(
    "workflow.langgraph.nodes.generate_summary",
    return_value=SUMMARY_RULE
)
@patch(
    "workflow.langgraph.nodes.is_ollama_available",
    return_value=True
)
def test_summary_path(
    mock_ollama,
    mock_generate,
    mock_enhance
):

    result = run_chat_graph(
        "What is sprint status?",
        mode="llm"
    )

    assert result["intent"] == INTENT_SUMMARY
    assert result["response"] == "Sprint is healthy."
    assert result["sprint_health"] == "GOOD"
    assert result["trace"] == []
    assert len(result["history"]) == 1

    mock_generate.assert_called_once()
    mock_enhance.assert_called_once()


@patch(
    "workflow.langgraph.nodes.enhance_risk",
    return_value=RISK_LLM
)
@patch(
    "workflow.langgraph.nodes.generate_risk",
    return_value=RISK_RULE
)
@patch(
    "workflow.langgraph.nodes.is_ollama_available",
    return_value=True
)
def test_risk_path(
    mock_ollama,
    mock_generate,
    mock_enhance
):

    result = run_chat_graph(
        "Any risks?",
        mode="llm"
    )

    assert result["intent"] == INTENT_RISK
    assert result["response"] == "Low risk sprint"
    assert result["risk_level"] == "LOW"
    assert result["alerts"] == []

    mock_generate.assert_called_once()
    mock_enhance.assert_called_once()


@patch(
    "workflow.langgraph.nodes.enhance_standup",
    return_value=STANDUP_LLM
)
@patch(
    "workflow.langgraph.nodes.generate_standup",
    return_value=STANDUP_RULE
)
@patch(
    "workflow.langgraph.nodes.is_ollama_available",
    return_value=True
)
def test_standup_path(
    mock_ollama,
    mock_generate,
    mock_enhance
):

    result = run_chat_graph(
        "Generate standup",
        mode="llm"
    )

    assert result["intent"] == INTENT_STANDUP
    assert result["response"] == "Team is on track."
    assert len(result["standups"]) == 1

    mock_generate.assert_called_once()
    mock_enhance.assert_called_once()


@patch(
    "workflow.langgraph.nodes.enhance_react",
    return_value=REACT_LLM
)
@patch(
    "workflow.langgraph.nodes.run_react",
    return_value=REACT_RULE
)
@patch(
    "workflow.langgraph.nodes.is_ollama_available",
    return_value=True
)
def test_react_path(
    mock_ollama,
    mock_run,
    mock_enhance
):

    result = run_chat_graph(
        "What tasks remain?",
        mode="llm"
    )

    assert result["intent"] == INTENT_REACT
    assert result["response"] == "Task A pending"
    assert len(result["trace"]) == 3
    assert result["trace"][1]["action"] == "get_tasks"

    mock_run.assert_called_once()
    mock_enhance.assert_called_once()


@patch(
    "workflow.langgraph.nodes.enhance_summary",
    return_value=SUMMARY_LLM
)
@patch(
    "workflow.langgraph.nodes.generate_summary",
    return_value=SUMMARY_RULE
)
@patch(
    "workflow.langgraph.nodes.is_ollama_available",
    return_value=True
)
def test_memory_path(
    mock_ollama,
    mock_generate,
    mock_enhance
):

    first = run_chat_graph(
        "What is sprint status?",
        mode="llm"
    )

    assert first["intent"] == INTENT_SUMMARY

    second = run_chat_graph(
        "continue",
        mode="llm"
    )

    assert second["intent"] == INTENT_SUMMARY
    assert len(second["history"]) == 2
    assert second["history"][0]["message"] == "What is sprint status?"
    assert second["history"][1]["message"] == "continue"

    assert mock_generate.call_count == 2
