from typing import Any, Dict

from agents.graph.graph_agent import run_graph_agent
from graphrag.builder.query_router import SearchMode


def run_graphrag_node(
    message: str,
    payload: Dict[str, Any],
) -> Dict[str, Any]:

    mode = payload.get("graph_mode")

    graph_context = payload.get("graph_context")

    result = run_graph_agent(
        message=message,
        graph_context=graph_context,
        mode=mode,
    )

    return {
        "entities": result.get("entities", []),
        "relations": result.get("relations", []),
        "communities": result.get("communities", []),
        "graph_paths": result.get("graph_paths", []),
        "paths": result.get("paths", []),
        "community_summary": result.get("community_summary", ""),
        "traversal": result.get("traversal", []),
        "graph_mode": result.get("graph_mode", SearchMode.LOCAL.value),
        "graph_response": result.get("response", ""),
        "entity_count": result.get("entity_count", 0),
        "relation_count": result.get("relation_count", 0),
    }
