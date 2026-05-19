from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Callable, Dict, List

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


class ParallelExecutor:

    def run(
        self,
        intents: List[str],
        message: str,
        mode: str = "llm",
        history_context: str = ""
    ) -> Dict[str, Dict[str, Any]]:

        runners = {
            intent: self._build_runner(
                intent,
                message,
                mode,
                history_context
            )
            for intent in intents
        }

        results = {}

        with ThreadPoolExecutor(
            max_workers=len(runners)
        ) as executor:

            futures = {
                executor.submit(runner): intent
                for intent, runner in runners.items()
            }

            for future in as_completed(futures):

                intent = futures[future]

                results[intent] = future.result()

        return results

    def _build_runner(
        self,
        intent: str,
        message: str,
        mode: str,
        history_context: str
    ) -> Callable[[], Dict[str, Any]]:

        def runner():

            rule_output = self._run_rule_agent(
                intent,
                message,
                history_context
            )

            agent_output = self._maybe_enhance(
                intent,
                rule_output,
                mode
            )

            formatted = format_chat_response(
                intent,
                agent_output
            )

            formatted["agent_intent"] = intent

            return formatted

        return runner

    def _run_rule_agent(
        self,
        intent: str,
        message: str,
        history_context: str
    ):

        if intent == INTENT_SUMMARY:

            return generate_summary()

        if intent == INTENT_STANDUP:

            return generate_standup()

        if intent == INTENT_RISK:

            return generate_risk()

        react_message = message

        if history_context:

            react_message = (
                f"{history_context}\n\n"
                f"Current question: {message}"
            )

        return run_react(react_message)

    def _maybe_enhance(
        self,
        intent: str,
        rule_output,
        mode: str
    ):

        if mode != "llm" or not is_ollama_available():

            return _normalize_agent_output(rule_output)

        try:

            if intent == INTENT_SUMMARY:

                return dict(
                    enhance_summary(rule_output)
                )

            if intent == INTENT_STANDUP:

                standups = (
                    rule_output
                    if isinstance(rule_output, list)
                    else rule_output.get("standups", [])
                )

                return _normalize_agent_output(
                    enhance_standup(standups)
                )

            if intent == INTENT_RISK:

                return dict(
                    enhance_risk(rule_output)
                )

            return dict(
                enhance_react(rule_output)
            )

        except Exception:

            return _normalize_agent_output(rule_output)
