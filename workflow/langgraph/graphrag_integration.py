from typing import Any, Dict

from a2a.core.events import A2AEvent, EventType
from a2a.core.stream_manager import get_stream_manager
from graphrag.builder.query_router import SearchMode
from workflow.langchain.graph_extension import merge_graph_output
from workflow.langgraph.graphrag_node import run_graphrag_node


def inject_graph_context(
    message: str,
    payload_base: Dict[str, Any],
) -> Dict[str, Any]:

    stream = get_stream_manager()

    stream.add_langgraph("graph_node")

    graph_context = run_graphrag_node(
        message,
        payload_base,
    )

    payload_base["graph_context"] = graph_context

    stream.add_flow("Graph → A2A")

    _emit_graph_events(graph_context)

    return graph_context


def _emit_graph_events(graph_context: Dict[str, Any]):

    stream = get_stream_manager()

    mode = graph_context.get("graph_mode", "local")

    stream.emit(
        A2AEvent(
            event_type=EventType.GRAPH_AGENT_CALLED,
            agent_id="graph",
            message="GraphAgent called",
        )
    )

    event_map = {
        SearchMode.LOCAL.value: EventType.GRAPH_LOCAL,
        SearchMode.GLOBAL.value: EventType.GRAPH_GLOBAL,
        SearchMode.DRIFT.value: EventType.GRAPH_DRIFT,
    }

    stream.emit(
        A2AEvent(
            event_type=event_map.get(
                mode,
                EventType.GRAPH_LOCAL,
            ),
            agent_id="graph",
            message=f"{mode} retrieval",
        )
    )

    if graph_context.get("communities"):

        stream.emit(
            A2AEvent(
                event_type=EventType.GRAPH_COMMUNITY_MERGE,
                agent_id="graph",
                message="Community merge",
            )
        )


def attach_graph_to_response(
    result: Dict[str, Any],
    graph_context: Dict[str, Any],
) -> Dict[str, Any]:

    result["graph_context"] = graph_context

    return merge_graph_output(result, graph_context)
