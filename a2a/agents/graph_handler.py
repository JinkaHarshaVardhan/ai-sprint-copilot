from typing import Any, Dict

from agents.graph.graph_agent import run_graph_agent


def handle_graph(payload: Dict[str, Any]) -> Dict[str, Any]:

    message = payload.get("message", "")

    graph_context = payload.get("graph_context", {})

    mode = payload.get("graph_mode")

    return run_graph_agent(
        message=message,
        graph_context=graph_context,
        mode=mode,
    )
