from typing import Any, Dict

from langgraph.graph import END, START, StateGraph

from scripts.memory.memory_manager import get_memory_manager
from workflow.merge.intent_splitter import detect_multi_intents
from workflow.merge.merge_manager import MergeManager
from workflow.langgraph.nodes import (
    intent_node,
    llm_node,
    memory_node,
    output_node,
    react_node,
    risk_node,
    standup_node,
    summary_node,
)
from workflow.langgraph.router import route_intent
from workflow.langgraph.state import GraphState

_compiled_graph = None

_RESPONSE_KEYS = (
    "intent",
    "intents",
    "response",
    "trace",
    "history",
    "context",
    "message",
    "merged",
    "parallel",
    "agent_count",
    "agents",
    "narrative",
    "recommendations",
    "health_explanation",
    "sprint_health",
    "completed_work",
    "in_progress_tasks",
    "pending_tasks",
    "blockers",
    "risk_level",
    "alerts",
    "risk_explanation",
    "priority",
    "standups",
    "answer",
    "rule_answer",
    "refined_answer",
)


def build_graph():

    graph = StateGraph(GraphState)

    graph.add_node("load_memory", memory_node)

    graph.add_node("detect_intent", intent_node)

    graph.add_node("run_summary", summary_node)

    graph.add_node("run_standup", standup_node)

    graph.add_node("run_risk", risk_node)

    graph.add_node("run_react", react_node)

    graph.add_node("llm_enhance", llm_node)

    graph.add_node("format_output", output_node)

    graph.add_edge(START, "load_memory")

    graph.add_edge("load_memory", "detect_intent")

    graph.add_conditional_edges(
        "detect_intent",
        route_intent,
        {
            "summary": "run_summary",
            "standup": "run_standup",
            "risk": "run_risk",
            "react": "run_react",
        },
    )

    graph.add_edge("run_summary", "llm_enhance")

    graph.add_edge("run_standup", "llm_enhance")

    graph.add_edge("run_risk", "llm_enhance")

    graph.add_edge("run_react", "llm_enhance")

    graph.add_edge("llm_enhance", "format_output")

    graph.add_edge("format_output", END)

    return graph.compile()


def get_graph():

    global _compiled_graph

    if _compiled_graph is None:

        _compiled_graph = build_graph()

    return _compiled_graph


def reset_graph():

    global _compiled_graph

    _compiled_graph = None


def run_chat_graph(
    message: str,
    mode: str = "llm"
) -> Dict[str, Any]:

    memory_manager = get_memory_manager()

    resolved_message = memory_manager.resolve_message(
        message
    )

    history_context = memory_manager.format_history_context()

    intents = detect_multi_intents(resolved_message)

    if len(intents) > 1:

        merge_result = MergeManager().execute(
            message=resolved_message,
            mode=mode,
            intents=intents,
            history_context=history_context,
            original_message=message,
        )

        memory_manager.add_turn(
            message,
            merge_result["intent"],
            merge_result["response"],
        )

        merge_result["history"] = memory_manager.get_history()

        merge_result["context"] = history_context

        merge_result["message"] = message

        return merge_result

    graph = get_graph()

    final_state = graph.invoke(
        {
            "message": message,
            "mode": mode,
            "trace": [],
        }
    )

    return to_chat_response(final_state)


def to_chat_response(state: GraphState) -> Dict[str, Any]:

    response = {}

    for key in _RESPONSE_KEYS:

        if key in state and state[key] is not None:

            response[key] = state[key]

    if "agent_output" in state:

        for key, value in state["agent_output"].items():

            if key not in response:

                response[key] = value

    return response
