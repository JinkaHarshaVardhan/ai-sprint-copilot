from scripts.agents.chat.chat_router import (
    INTENT_REACT,
    INTENT_RISK,
    INTENT_STANDUP,
    INTENT_SUMMARY,
    detect_intent,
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


def handle_chat(
    message,
    mode="llm",
    history_context=None
):

    intent = detect_intent(message)

    react_message = message

    if history_context:

        react_message = (
            f"{history_context}\n\n"
            f"Current question: {message}"
        )

    if intent == INTENT_SUMMARY:

        agent_output = _run_summary(mode)

    elif intent == INTENT_STANDUP:

        agent_output = _run_standup(mode)

    elif intent == INTENT_RISK:

        agent_output = _run_risk(mode)

    else:

        agent_output = _run_react(react_message)

    return format_chat_response(intent, agent_output)


def _run_summary(mode):

    rule_output = generate_summary()

    return _maybe_enhance(
        mode,
        rule_output,
        enhance_summary
    )


def _run_standup(mode):

    rule_output = generate_standup()

    return _maybe_enhance(
        mode,
        rule_output,
        enhance_standup
    )


def _run_risk(mode):

    rule_output = generate_risk()

    return _maybe_enhance(
        mode,
        rule_output,
        enhance_risk
    )


def _run_react(message):

    rule_output = run_react(message)

    return enhance_react(rule_output)


def _maybe_enhance(mode, rule_output, enhance_fn):

    if mode != "llm":

        return _normalize_agent_output(rule_output)

    if not is_ollama_available():

        return _normalize_agent_output(rule_output)

    try:

        return _normalize_agent_output(
            enhance_fn(rule_output)
        )

    except Exception:

        return _normalize_agent_output(rule_output)


def _normalize_agent_output(output):

    if isinstance(output, list):

        return {
            "standups": output
        }

    return dict(output)


def format_chat_response(intent, agent_output):

    result = dict(agent_output)

    result["intent"] = intent

    result["response"] = _extract_response(
        intent,
        agent_output
    )

    result.setdefault(
        "trace",
        agent_output.get("trace", [])
    )

    return result


def _extract_response(intent, output):

    if intent == INTENT_SUMMARY:

        return (
            output.get("narrative")
            or f"Sprint {output.get('sprint_health', 'unknown')}"
        )

    if intent == INTENT_STANDUP:

        return (
            output.get("narrative")
            or "Standup generated"
        )

    if intent == INTENT_RISK:

        return (
            output.get("risk_explanation")
            or output.get("narrative")
            or f"{output.get('risk_level', 'UNKNOWN')} risk sprint"
        )

    return (
        output.get("answer")
        or output.get("refined_answer")
        or ""
    )
