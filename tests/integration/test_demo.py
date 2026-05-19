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
    "workflow.merge.merge_manager.run_merge_refine_chain",
    return_value={
        "narrative": "Demo merged narrative",
        "recommendations": "Demo recommendations",
        "refined_answer": "Demo unified response",
    }
)
@patch(
    "workflow.merge.merge_manager.is_ollama_available",
    return_value=True
)
@patch(
    "workflow.merge.parallel_executor.enhance_risk",
    return_value={**RISK_RULE, "risk_explanation": "Low risk"}
)
@patch(
    "workflow.merge.parallel_executor.enhance_summary",
    return_value={**SUMMARY_RULE, "narrative": "Healthy"}
)
@patch(
    "workflow.merge.parallel_executor.generate_risk",
    return_value=RISK_RULE
)
@patch(
    "workflow.merge.parallel_executor.generate_summary",
    return_value=SUMMARY_RULE
)
def test_demo_status_and_risks_query(
    mock_summary,
    mock_risk,
    mock_enhance_summary,
    mock_enhance_risk,
    mock_ollama,
    mock_refine,
):

    result = run_chat_graph(
        "What is sprint status and risks?",
        mode="llm",
    )

    assert result["intent"] == "merge"
    assert result["response"] == "Demo unified response"
    assert result["parallel"] is True
    assert len(result["trace"]) >= 0
    assert "history" in result


@patch(
    "workflow.merge.parallel_executor.is_ollama_available",
    return_value=False
)
@patch(
    "workflow.merge.parallel_executor.enhance_react",
    return_value=REACT_RULE
)
@patch(
    "workflow.merge.parallel_executor.enhance_standup",
    return_value={
        "standups": [],
        "narrative": "Standup done",
    }
)
@patch(
    "workflow.merge.parallel_executor.run_react",
    return_value=REACT_RULE
)
@patch(
    "workflow.merge.parallel_executor.generate_standup",
    return_value=[]
)
def test_demo_standup_and_tasks(
    mock_standup,
    mock_react,
    mock_enhance_standup,
    mock_enhance_react,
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
