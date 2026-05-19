from scripts.agents.chat.chat_agent import (
    _normalize_agent_output,
    format_chat_response,
)
from scripts.agents.chat.chat_router import (
    INTENT_REACT,
    INTENT_RISK,
    INTENT_STANDUP,
    INTENT_SUMMARY,
)
from scripts.agents.react.llm_react import enhance_react
from scripts.agents.react.react_agent import run_react
from scripts.agents.risk.llm_risk import enhance_risk
from scripts.agents.risk.risk_agent import generate_risk
from scripts.agents.standup.llm_standup import enhance_standup
from scripts.agents.standup.standup_agent import generate_standup
from scripts.agents.summary.llm_summary import enhance_summary
from scripts.agents.summary.summary_agent import generate_summary
from scripts.integrations.llm.llm_client import is_ollama_available
from scripts.memory.memory_manager import get_memory_manager
from workflow.langgraph.router import detect_graph_intent
from workflow.langgraph.state import GraphState


def memory_node(state: GraphState) -> GraphState:

    manager = get_memory_manager()

    message = state["message"]

    resolved_message = manager.resolve_message(message)

    return {
        **state,
        "resolved_message": resolved_message,
        "history": manager.get_history(),
        "context": manager.format_history_context(),
        "trace": state.get("trace", []),
    }


def intent_node(state: GraphState) -> GraphState:

    intent = detect_graph_intent(state)

    return {
        **state,
        "intent": intent,
    }


def summary_node(state: GraphState) -> GraphState:

    rule_output = generate_summary()

    return {
        **state,
        "agent_output": dict(rule_output),
    }


def standup_node(state: GraphState) -> GraphState:

    rule_output = generate_standup()

    return {
        **state,
        "agent_output": _normalize_agent_output(rule_output),
    }


def risk_node(state: GraphState) -> GraphState:

    rule_output = generate_risk()

    return {
        **state,
        "agent_output": dict(rule_output),
    }


def react_node(state: GraphState) -> GraphState:

    react_message = state.get(
        "resolved_message",
        state["message"]
    )

    context = state.get("context", "")

    if context:

        react_message = (
            f"{context}\n\n"
            f"Current question: {react_message}"
        )

    rule_output = run_react(react_message)

    return {
        **state,
        "agent_output": dict(rule_output),
        "trace": rule_output.get("trace", []),
    }


def llm_node(state: GraphState) -> GraphState:

    mode = state.get("mode", "llm")

    intent = state["intent"]

    agent_output = dict(state["agent_output"])

    if mode != "llm" or not is_ollama_available():

        return {
            **state,
            "agent_output": agent_output,
        }

    try:

        if intent == INTENT_SUMMARY:

            agent_output = dict(
                enhance_summary(agent_output)
            )

        elif intent == INTENT_STANDUP:

            rule_for_enhance = agent_output.get(
                "standups",
                []
            )

            agent_output = _normalize_agent_output(
                enhance_standup(rule_for_enhance)
            )

        elif intent == INTENT_RISK:

            agent_output = dict(
                enhance_risk(agent_output)
            )

        else:

            agent_output = dict(
                enhance_react(agent_output)
            )

            state = {
                **state,
                "trace": agent_output.get(
                    "trace",
                    state.get("trace", [])
                ),
            }

    except Exception:

        pass

    return {
        **state,
        "agent_output": agent_output,
    }


def output_node(state: GraphState) -> GraphState:

    intent = state["intent"]

    agent_output = state["agent_output"]

    formatted = format_chat_response(
        intent,
        agent_output
    )

    manager = get_memory_manager()

    manager.add_turn(
        state["message"],
        formatted["intent"],
        formatted["response"]
    )

    formatted["history"] = manager.get_history()

    return {
        **state,
        **formatted,
        "response": formatted["response"],
        "trace": formatted.get(
            "trace",
            state.get("trace", [])
        ),
    }
