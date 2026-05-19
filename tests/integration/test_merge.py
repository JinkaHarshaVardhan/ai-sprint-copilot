from unittest.mock import patch

import pytest

from scripts.agents.chat.chat_router import (
    INTENT_REACT,
    INTENT_RISK,
    INTENT_STANDUP,
    INTENT_SUMMARY,
)
from scripts.memory.memory_manager import reset_memory_manager
from workflow.langgraph.graph_builder import reset_graph, run_chat_graph
from workflow.merge.intent_splitter import detect_multi_intents
from workflow.merge.merge_manager import MergeManager
from workflow.merge.parallel_executor import ParallelExecutor
from workflow.merge.response_builder import build_merged_payload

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

STANDUP_RULE = [
    {
        "developer": "dev1",
        "yesterday": ["Fix"],
        "today": ["API"],
        "blockers": [],
    }
]

REACT_RULE = {
    "trace": [{"action": "get_tasks"}],
    "answer": "Task A pending",
}


@pytest.fixture(autouse=True)
def isolated_session():

    reset_memory_manager(max_items=10)

    reset_graph()

    yield

    reset_memory_manager(max_items=10)

    reset_graph()


def test_detect_status_and_risks():

    intents = detect_multi_intents(
        "What is sprint status and risks?"
    )

    assert INTENT_SUMMARY in intents
    assert INTENT_RISK in intents
    assert len(intents) == 2


def test_detect_summary_and_standup():

    intents = detect_multi_intents(
        "Give me summary and standup"
    )

    assert INTENT_SUMMARY in intents
    assert INTENT_STANDUP in intents


def test_detect_risk_and_tasks():

    intents = detect_multi_intents(
        "Show risks and remaining tasks"
    )

    assert INTENT_RISK in intents
    assert INTENT_REACT in intents


def test_detect_activity_and_blockers():

    intents = detect_multi_intents(
        "Show team activity and blockers"
    )

    assert INTENT_REACT in intents
    assert INTENT_RISK in intents


def test_standup_and_tasks():

    intents = detect_multi_intents(
        "Generate standup and remaining tasks"
    )

    assert intents == [INTENT_STANDUP, INTENT_REACT]
    assert INTENT_RISK not in intents


def test_status_and_blockers():

    intents = detect_multi_intents(
        "Status plus blockers"
    )

    assert intents == [INTENT_SUMMARY, INTENT_RISK]
    assert len(intents) == 2


@patch(
    "workflow.merge.parallel_executor.enhance_risk",
    return_value={**RISK_RULE, "risk_explanation": "Low risk"}
)
@patch(
    "workflow.merge.parallel_executor.enhance_summary",
    return_value={**SUMMARY_RULE, "narrative": "Healthy sprint"}
)
@patch(
    "workflow.merge.parallel_executor.generate_risk",
    return_value=RISK_RULE
)
@patch(
    "workflow.merge.parallel_executor.generate_summary",
    return_value=SUMMARY_RULE
)
@patch(
    "workflow.merge.parallel_executor.is_ollama_available",
    return_value=False
)
def test_parallel_executor_runs_both_agents(
    mock_ollama,
    mock_summary,
    mock_risk,
    mock_enhance_summary,
    mock_enhance_risk,
):

    executor = ParallelExecutor()

    results = executor.run(
        [INTENT_SUMMARY, INTENT_RISK],
        "What is sprint status and risks?",
        mode="rule",
    )

    assert set(results.keys()) == {
        INTENT_SUMMARY,
        INTENT_RISK,
    }

    mock_summary.assert_called_once()
    mock_risk.assert_called_once()


def test_response_builder_merges_trace_and_recommendations():

    payload = build_merged_payload(
        {
            INTENT_SUMMARY: {
                "response": "Sprint GOOD",
                "narrative": "Healthy",
                "recommendations": "Ship it",
                "trace": [],
            },
            INTENT_RISK: {
                "response": "Low risk",
                "narrative": "Calm",
                "recommendations": "Watch deadlines",
                "trace": [
                    {"action": "risk_engine"}
                ],
            },
        }
    )

    assert payload["intent"] == "merge"
    assert len(payload["intents"]) == 2
    assert len(payload["trace"]) == 1
    assert "Ship it" in payload["recommendations"]
    assert "Watch deadlines" in payload["recommendations"]


@patch(
    "workflow.merge.merge_manager.run_merge_refine_chain",
    return_value={
        "narrative": "Merged narrative",
        "recommendations": "Merged recs",
        "refined_answer": "Unified answer",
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
def test_merge_manager_summary_and_risk(
    mock_summary,
    mock_risk,
    mock_enhance_summary,
    mock_enhance_risk,
    mock_ollama,
    mock_refine,
):

    result = MergeManager().execute(
        "What is sprint status and risks?",
        mode="llm",
    )

    assert result["intent"] == "merge"
    assert result["merged"] is True
    assert result["parallel"] is True
    assert result["response"] == "Unified answer"
    assert INTENT_SUMMARY in result["agents"]
    assert INTENT_RISK in result["agents"]


@patch(
    "workflow.merge.parallel_executor.enhance_standup",
    return_value={
        "standups": STANDUP_RULE,
        "narrative": "Standup ready",
    }
)
@patch(
    "workflow.merge.parallel_executor.enhance_react",
    return_value=REACT_RULE
)
@patch(
    "workflow.merge.parallel_executor.generate_standup",
    return_value=STANDUP_RULE
)
@patch(
    "workflow.merge.parallel_executor.run_react",
    return_value=REACT_RULE
)
@patch(
    "workflow.merge.parallel_executor.is_ollama_available",
    return_value=False
)
def test_chat_merge_summary_and_standup(
    mock_ollama,
    mock_react,
    mock_standup,
    mock_enhance_react,
    mock_enhance_standup,
):

    response = run_chat_graph(
        "Generate standup and remaining tasks",
        mode="rule",
    )

    assert response["intent"] == "merge"
    assert INTENT_STANDUP in response["intents"]
    assert INTENT_REACT in response["intents"]
    assert response["merged"] is True


@patch(
    "workflow.langgraph.nodes.generate_summary",
    return_value=SUMMARY_RULE
)
def test_chat_single_intent_fallback_to_langgraph(
    mock_summary
):

    result = run_chat_graph(
        "What is sprint status?",
        mode="rule",
    )

    assert result["intent"] == INTENT_SUMMARY
    assert result.get("merged") is not True

    mock_summary.assert_called_once()
