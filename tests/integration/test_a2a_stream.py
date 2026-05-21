from unittest.mock import patch

from fastapi.testclient import TestClient

from a2a.core.a2a_client import A2AClient
from a2a.core.events import EventType
from a2a.core.message import A2AMessage
from a2a.core.stream_manager import get_stream_manager
from scripts.backend.app import app

client = TestClient(app)

SUMMARY_OUTPUT = {
    "sprint_health": "GOOD",
    "completed_work": [],
    "in_progress_tasks": [],
    "pending_tasks": [],
    "blockers": [],
    "narrative": "Healthy.",
    "recommendations": "Go.",
}


@patch(
    "a2a.agents.handlers.generate_summary",
    return_value=SUMMARY_OUTPUT,
)
def test_stream_manager_logs_and_traces(mock_summary):

    client_a2a = A2AClient()

    client_a2a.send_message(
        "summary",
        A2AMessage.from_text("user", "status"),
        payload={"mode": "rule"},
    )

    stream = get_stream_manager()

    obs = stream.observability()

    assert obs["langgraph_trace"] == []

    assert len(obs["logs"]) >= 2

    types = {log["type"] for log in obs["logs"]}

    assert EventType.SEND_MESSAGE.value in types

    assert EventType.TASK_COMPLETED.value in types

    working = [
        log for log in obs["logs"]
        if log.get("status") == "WORKING"
    ]

    completed = [
        log for log in obs["logs"]
        if log.get("status") == "COMPLETED"
    ]

    assert working

    assert completed

    for log in obs["logs"]:

        if log.get("taskId"):

            assert log.get("contextId")


@patch(
    "a2a.agents.handlers.generate_summary",
    return_value=SUMMARY_OUTPUT,
)
@patch(
    "a2a.agents.handlers.generate_risk",
    return_value={
        "risk_level": "LOW",
        "alerts": [],
        "risk_explanation": "ok",
        "recommendations": "watch",
    },
)
def test_chat_response_includes_a2a_stream_data(
    mock_risk,
    mock_summary,
):

    from scripts.memory.memory_manager import reset_memory_manager
    from workflow.langgraph.graph_builder import reset_graph, run_chat_graph

    reset_memory_manager(max_items=10)

    reset_graph()

    response = run_chat_graph(
        "What is sprint status and risks?",
        mode="rule",
    )

    a2a = response["a2a"]

    assert a2a["flow"]

    assert a2a["logs"]

    assert "langchain_merge" in a2a["langgraph_trace"]

    assert a2a["tasks"]

    assert len(a2a["agent_cards"]) >= 9


def test_observability_endpoint():

    response = client.get("/a2a/observability")

    assert response.status_code == 200

    data = response.json()

    assert "logs" in data

    assert "flow" in data

    assert "langgraph_trace" in data

    assert "langchain_trace" in data
