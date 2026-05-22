from unittest.mock import patch

from scripts.agents.chat.chat_router import (
    INTENT_REACT,
    INTENT_RISK,
    INTENT_STANDUP,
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
    "narrative": "Sprint is healthy.",
    "recommendations": "Keep momentum.",
}

RISK_RULE = {
    "risk_level": "LOW",
    "alerts": [],
    "risk_explanation": "Low risk sprint",
    "recommendations": "Continue monitoring.",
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
    "narrative": "Tasks remain.",
    "recommendations": "Prioritize.",
}


def _reset_session():

    reset_memory_manager(max_items=10)

    reset_graph()


@patch(
    "a2a.agents.handlers.is_ollama_available",
    return_value=False,
)
@patch(
    "a2a.agents.handlers.generate_risk",
    return_value=RISK_RULE,
)
@patch(
    "a2a.agents.handlers.generate_summary",
    return_value=SUMMARY_RULE,
)
def test_a2a_chat_merge_status_and_risks(
    mock_summary,
    mock_risk,
    mock_ollama,
):

    _reset_session()

    response = run_chat_graph(
        "What is sprint status and risks?",
        mode="rule",
    )

    assert response["intent"] == "merge"

    assert response["merged"] is True

    assert INTENT_SUMMARY in response["intents"]

    assert INTENT_RISK in response["intents"]

    assert "a2a" in response

    assert "Summary → Merge" in response["a2a"]["flow"]

    assert "Risk → Merge" in response["a2a"]["flow"]

    assert response["a2a"]["langgraph_trace"]

    mock_summary.assert_called_once()

    mock_risk.assert_called_once()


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
    return_value=STANDUP_RULE,
)
def test_a2a_chat_merge_standup_and_tasks(
    mock_standup,
    mock_react,
    mock_ollama,
):

    _reset_session()

    response = run_chat_graph(
        "Generate standup and remaining tasks",
        mode="rule",
    )

    assert response["intent"] == "merge"

    assert INTENT_STANDUP in response["intents"]

    assert INTENT_REACT in response["intents"]

    flow = response["a2a"]["flow"]

    assert any("Standup" in edge for edge in flow)

    assert "Merge → Output" in flow


@patch(
    "a2a.agents.handlers.generate_summary",
    return_value=SUMMARY_RULE,
)
def test_a2a_single_agent_flow_router_to_summary(mock_summary):

    _reset_session()

    response = run_chat_graph(
        "What is sprint status?",
        mode="rule",
    )

    assert response["intent"] == INTENT_SUMMARY

    assert "Graph → A2A" in response["a2a"]["flow"]

    assert "Router → Summary" in response["a2a"]["flow"]

    assert "graphrag" in response or "graph_context" in response

    statuses = {
        t["status"]
        for t in response["a2a"]["tasks"]
    }

    assert "COMPLETED" in statuses

    mock_summary.assert_called_once()
