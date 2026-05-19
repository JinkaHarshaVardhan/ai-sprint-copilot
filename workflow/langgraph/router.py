from scripts.agents.chat.chat_router import (
    INTENT_REACT,
    INTENT_RISK,
    INTENT_STANDUP,
    INTENT_SUMMARY,
    detect_intent,
)
from workflow.langgraph.state import GraphState


def route_intent(state: GraphState) -> str:

    intent = state.get("intent", INTENT_REACT)

    if intent == INTENT_SUMMARY:

        return "summary"

    if intent == INTENT_STANDUP:

        return "standup"

    if intent == INTENT_RISK:

        return "risk"

    return "react"


def detect_graph_intent(state: GraphState) -> str:

    message = state.get(
        "resolved_message",
        state.get("message", "")
    )

    return detect_intent(message)
