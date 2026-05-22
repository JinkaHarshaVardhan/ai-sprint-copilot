from unittest.mock import patch

from agents.graph.graph_agent import run_graph_agent
from graphrag.builder.graph_builder import GraphBuilder


@patch.object(GraphBuilder, "collect_sources")
def test_graph_agent_returns_graph_fields(mock_sources, sample_sources):

    mock_sources.return_value = sample_sources

    result = run_graph_agent(
        "What risks affect calculator tasks?",
        mode="local",
        rebuild=True,
    )

    assert result["intent"] == "graph"

    assert "entities" in result

    assert "relations" in result

    assert result["graph_mode"] == "local"

    assert result["response"]


@patch.object(GraphBuilder, "collect_sources")
def test_graph_agent_drift_mode(mock_sources, sample_sources):

    mock_sources.return_value = sample_sources

    result = run_graph_agent(
        "How is harsha related to overdue work?",
        mode="drift",
        rebuild=True,
    )

    assert result["graph_mode"] == "drift"

    assert "communities" in result
