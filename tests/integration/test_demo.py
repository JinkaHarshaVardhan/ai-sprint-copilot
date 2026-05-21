from unittest.mock import patch

import pytest

from scripts.agents.chat.chat_router import (
    INTENT_REACT,
    INTENT_RISK,
    INTENT_SUMMARY,
)
from scripts.memory.memory_manager import reset_memory_manager
from workflow.langgraph.graph_builder import reset_graph, run_chat_graph

SUMMARY_RULE = {
    "sprint_health": "GOOD",
    "completed_work": ["Task A"],
    "in_progress_tasks": [],
    "pending_tasks": [],
    "blockers": [],
}

RISK_RULE = {
    "risk_level": "LOW",
    "alerts": [],
}

REACT_RULE = {
    "trace": [{"action": "get_tasks"}],
    "answer": "Pending tasks listed",
}


@pytest.fixture(autouse=True)
def isolated_session():

    reset_memory_manager(max_items=10)

    reset_graph()

    yield

    reset_memory_manager(max_items=10)

    reset_graph()


@patch(
    "workflow.langgraph.a2a_supervisor.run_merge_refine_chain",
    return_value={
        "narrative": "Demo merged narrative",
        "recommendations": "Demo recommendations",
        "refined_answer": "Demo unified response",
    },
)
@patch(
    "workflow.langgraph.a2a_supervisor.is_ollama_available",
    return_value=True,
)
@patch(
    "a2a.agents.handlers.is_ollama_available",
    return_value=True,
)
@patch(
    "a2a.agents.handlers.enhance_risk",
    return_value={**RISK_RULE, "risk_explanation": "Low risk"},
)
@patch(
    "a2a.agents.handlers.enhance_summary",
    return_value={**SUMMARY_RULE, "narrative": "Healthy"},
)
@patch(
    "a2a.agents.handlers.generate_risk",
    return_value=RISK_RULE,
)
@patch(
    "a2a.agents.handlers.generate_summary",
    return_value=SUMMARY_RULE,
)
def test_demo_status_and_risks_query(
    mock_summary,
    mock_risk,
    mock_enhance_summary,
    mock_enhance_risk,
    mock_handlers_ollama,
    mock_supervisor_ollama,
    mock_refine,
):

    result = run_chat_graph(
        "What is sprint status and risks?",
        mode="llm",
    )

    assert result["intent"] == "merge"
    assert result["response"] == "Demo unified response"
    assert result.get("merged") is True
    assert "a2a" in result
    assert "history" in result


@patch(
    "a2a.agents.handlers.is_ollama_available",
    return_value=False,
)
@patch(
    "a2a.agents.handlers.run_react",
    return_value=REACT_RULE,
)
@patch(
    "a2a.agents.handlers.generate_standup",
    return_value=[],
)
def test_demo_standup_and_tasks(
    mock_standup,
    mock_react,
    mock_ollama,
):

    result = run_chat_graph(
        "Generate standup and remaining tasks",
        mode="rule",
    )

    assert result["intent"] == "merge"
    assert INTENT_REACT in result["intents"]


def test_demo_runner_questions_defined():

    from scripts.demo.run_demo import DEMO_QUESTIONS

    assert len(DEMO_QUESTIONS) >= 4

    assert any(
        "status" in question.lower()
        for question in DEMO_QUESTIONS
    )
