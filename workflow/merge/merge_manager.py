from typing import Any, Dict, List, Optional

from scripts.integrations.llm.llm_client import is_ollama_available
from workflow.langchain.chains import run_merge_refine_chain
from workflow.merge.intent_splitter import detect_multi_intents
from workflow.merge.parallel_executor import ParallelExecutor
from workflow.merge.response_builder import (
    build_merged_payload,
    format_agent_outputs_for_prompt,
)


class MergeManager:

    def __init__(self):

        self.executor = ParallelExecutor()

    def should_merge(self, message: str) -> bool:

        return len(detect_multi_intents(message)) > 1

    def execute(
        self,
        message: str,
        mode: str = "llm",
        intents: Optional[List[str]] = None,
        history_context: str = "",
        original_message: Optional[str] = None
    ) -> Dict[str, Any]:

        target_intents = intents or detect_multi_intents(
            message
        )

        if len(target_intents) <= 1:

            return self._build_fallback_payload(
                message,
                target_intents
            )

        agent_results = self.executor.run(
            target_intents,
            message,
            mode=mode,
            history_context=history_context,
        )

        refined_text = ""

        parsed = {}

        if mode == "llm" and is_ollama_available():

            try:

                agent_blob = format_agent_outputs_for_prompt(
                    agent_results
                )

                parsed = run_merge_refine_chain(
                    original_message or message,
                    agent_blob,
                )

                refined_text = (
                    parsed.get("refined_answer")
                    or parsed.get("narrative")
                    or ""
                )

            except Exception:

                refined_text = ""

        payload = build_merged_payload(
            agent_results,
            refined_text=refined_text
        )

        if parsed.get("narrative"):

            payload["narrative"] = parsed["narrative"]

        if parsed.get("recommendations"):

            payload["recommendations"] = parsed[
                "recommendations"
            ]

        payload["parallel"] = True

        payload["agent_count"] = len(agent_results)

        return payload

    def _build_fallback_payload(
        self,
        message: str,
        intents: List[str]
    ) -> Dict[str, Any]:

        return {
            "intent": intents[0] if intents else "react",
            "intents": intents,
            "response": message,
            "trace": [],
            "merged": False,
        }
