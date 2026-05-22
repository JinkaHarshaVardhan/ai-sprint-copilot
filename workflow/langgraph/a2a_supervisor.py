from typing import Any, Dict, List

from scripts.memory.memory_manager import get_memory_manager
from a2a.core.a2a_client import A2AClient
from a2a.core.agent_registry import get_agent_registry
from a2a.core.context import A2AContext
from a2a.core.events import A2AEvent, EventType
from a2a.core.message import A2AMessage
from a2a.core.stream_manager import (
    get_stream_manager,
    reset_stream_manager,
)
from a2a.core.task_manager import (
    get_task_manager,
    reset_task_manager,
)
from workflow.langchain.a2a_formatter import (
    build_a2a_response_envelope,
    format_agent_cards,
)
from workflow.langchain.chains import run_merge_refine_chain
from workflow.langchain.parsers import merge_output_parser
from workflow.langchain.prompts import MERGE_REFINE_PROMPT
from workflow.merge.response_builder import (
    build_merged_payload,
    format_agent_outputs_for_prompt,
)
from scripts.backend.project_config.project_context import get_project_context
from scripts.integrations.llm.llm_client import is_ollama_available
from workflow.langgraph.graphrag_integration import (
    attach_graph_to_response,
    inject_graph_context,
)

EXECUTABLE_AGENTS = {
    "summary",
    "standup",
    "risk",
    "react",
}


def run_a2a_chat_graph(
    message: str,
    mode: str = "llm",
) -> Dict[str, Any]:

    reset_stream_manager()

    reset_task_manager()

    stream = get_stream_manager()

    tasks = get_task_manager()

    client = A2AClient()

    registry = get_agent_registry()

    project = get_project_context()

    memory_manager = get_memory_manager()

    resolved_message = memory_manager.resolve_message(
        message
    )

    history_context = memory_manager.format_history_context()

    context = A2AContext(
        metadata={
            "original_message": message,
            "resolved_message": resolved_message,
        }
    )

    stream.add_langgraph("load_memory")

    memory_result = client.send_message(
        "memory",
        A2AMessage.from_text("user", message),
        context=context,
        payload={"message": message},
    )

    stream.add_langgraph("a2a_router")

    router_result = client.send_message(
        "router",
        A2AMessage.from_text("user", resolved_message),
        context=context,
        payload={"message": resolved_message},
    )

    route_data = router_result["result"]

    intents: List[str] = route_data.get("intents", ["react"])

    stream.emit(
        A2AEvent(
            event_type=EventType.ROUTER_ROUTE,
            agent_id="router",
            message=f"Routed to: {', '.join(intents)}",
            context_id=context.context_id,
        )
    )

    graph_context = inject_graph_context(
        resolved_message,
        {
            "message": resolved_message,
            "mode": mode,
        },
    )

    payload_base = {
        "message": resolved_message,
        "mode": mode,
        "history_context": history_context,
        "original_message": message,
        "project_context": project.to_dict(),
        "graph_context": graph_context,
    }

    if len(intents) > 1:

        return _run_multi_agent_path(
            message=message,
            mode=mode,
            intents=intents,
            client=client,
            context=context,
            payload_base=payload_base,
            stream=stream,
            tasks=tasks,
            registry=registry,
            memory_manager=memory_manager,
        )

    return _run_single_agent_path(
        message=message,
        mode=mode,
        intent=intents[0],
        client=client,
        context=context,
        payload_base=payload_base,
        stream=stream,
        tasks=tasks,
        registry=registry,
        memory_manager=memory_manager,
    )


def _run_single_agent_path(
    message,
    mode,
    intent,
    client,
    context,
    payload_base,
    stream,
    tasks,
    registry,
    memory_manager,
):

    agent_id = _map_intent_to_agent(intent)

    stream.add_flow(f"Router → {agent_id.title()}")

    stream.add_langgraph(f"a2a_send_{agent_id}")

    response = client.send_message(
        agent_id,
        A2AMessage.from_text("user", payload_base["message"]),
        context=context,
        payload=payload_base,
    )

    result = response["result"]

    result["intent"] = intent

    if "response" not in result:

        result["response"] = _extract_response(result, intent)

    memory_manager.add_turn(
        message,
        result.get("intent", intent),
        result["response"],
    )

    result["history"] = memory_manager.get_history()

    graph_ctx = payload_base.get("graph_context", {})

    result = attach_graph_to_response(result, graph_ctx)

    return _finalize_envelope(
        result,
        stream,
        tasks,
        registry,
        get_project_context(),
    )


def _finalize_envelope(
    result,
    stream,
    tasks,
    registry,
    project,
):

    envelope = build_a2a_response_envelope(
        result,
        stream.observability(),
        [t.to_dict() for t in tasks.list_tasks()],
        format_agent_cards(registry.list_cards()),
    )

    envelope["project"] = project.to_dict()

    return envelope


def _run_multi_agent_path(
    message,
    mode,
    intents,
    client,
    context,
    payload_base,
    stream,
    tasks,
    registry,
    memory_manager,
):

    stream.add_langgraph("parallel_fanout")

    stream.add_flow("Router → " + ", ".join(
        _map_intent_to_agent(i).title()
        for i in intents
        if _map_intent_to_agent(i) in EXECUTABLE_AGENTS
    ))

    agent_results: Dict[str, Dict[str, Any]] = {}

    executable = [
        i for i in intents
        if _map_intent_to_agent(i) in EXECUTABLE_AGENTS
    ]

    for intent in executable:

        agent_id = _map_intent_to_agent(intent)

        stream.add_flow(f"{agent_id.title()} → Merge")

        stream.add_langgraph(f"a2a_send_{agent_id}")

        response = client.send_message(
            agent_id,
            A2AMessage.from_text(
                "user",
                payload_base["message"],
            ),
            context=context,
            payload=payload_base,
        )

        agent_results[agent_id] = response["result"]

    stream.add_langgraph("langchain_merge")

    stream.add_langchain("PromptTemplate")

    stream.add_langchain("RunnableParallel")

    merged = _merge_results(
        agent_results,
        payload_base,
        mode,
    )

    stream.add_flow("Merge → Output")

    stream.add_langgraph("format_output")

    memory_manager.add_turn(
        message,
        merged["intent"],
        merged["response"],
    )

    merged["history"] = memory_manager.get_history()

    graph_ctx = payload_base.get("graph_context", {})

    merged = attach_graph_to_response(merged, graph_ctx)

    project = get_project_context()

    return _finalize_envelope(
        merged,
        stream,
        tasks,
        registry,
        project,
    )


def _merge_results(
    agent_results: Dict[str, Dict[str, Any]],
    payload_base: Dict[str, Any],
    mode: str,
) -> Dict[str, Any]:

    refined_text = ""

    parsed = {}

    if mode == "llm" and is_ollama_available():

        try:

            stream = get_stream_manager()

            stream.add_langchain("RunnableSequence")

            blob = format_agent_outputs_for_prompt(
                agent_results
            )

            parsed = run_merge_refine_chain(
                payload_base.get("original_message", ""),
                blob,
            )

            refined_text = (
                parsed.get("refined_answer")
                or parsed.get("narrative")
                or ""
            )

            stream.add_langchain("MergeOutputParser")

        except Exception:

            refined_text = ""

    payload = build_merged_payload(
        agent_results,
        refined_text=refined_text,
    )

    if parsed.get("narrative"):

        payload["narrative"] = parsed["narrative"]

    if parsed.get("recommendations"):

        payload["recommendations"] = parsed["recommendations"]

    return payload


def _map_intent_to_agent(intent: str) -> str:

    mapping = {
        "summary": "summary",
        "standup": "standup",
        "risk": "risk",
        "react": "react",
        "merge": "merge",
        "memory": "memory",
        "github": "github",
        "plane": "plane",
        "router": "router",
    }

    return mapping.get(intent, "react")


def _extract_response(result: Dict[str, Any], intent: str) -> str:

    if result.get("response"):

        return result["response"]

    if intent == "summary":

        return result.get("narrative") or f"Sprint {result.get('sprint_health', 'unknown')}"

    if intent == "standup":

        return result.get("narrative") or "Standup generated"

    if intent == "risk":

        return (
            result.get("risk_explanation")
            or f"{result.get('risk_level', 'UNKNOWN')} risk"
        )

    return result.get("answer") or result.get("refined_answer") or ""
