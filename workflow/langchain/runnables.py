import json
from typing import Any, Dict

from langchain_core.runnables import (
    RunnableLambda,
    RunnableParallel,
    RunnablePassthrough,
)

from scripts.integrations.llm.llm_client import (
    generate_response,
    is_ollama_available,
)
from workflow.langchain.parsers import merge_output_parser
from workflow.langchain.prompts import MERGE_REFINE_PROMPT


def _format_prompt_input(inputs: Dict[str, Any]) -> Dict[str, str]:

    return {
        "user_message": inputs["user_message"],
        "agent_outputs": inputs["agent_outputs"],
    }


def _call_llm(prompt_text: str) -> str:

    return generate_response(
        "You are a sprint merge assistant.",
        prompt_text
    )


def _invoke_merge_llm(formatted: Dict[str, str]) -> str:

    prompt_text = MERGE_REFINE_PROMPT.format(
        user_message=formatted["user_message"],
        agent_outputs=formatted["agent_outputs"],
    )

    return _call_llm(prompt_text)


def build_merge_runnable():

    return RunnableParallel(
        {
            "formatted": (
                RunnablePassthrough()
                | RunnableLambda(_format_prompt_input)
            ),
            "raw_inputs": RunnablePassthrough(),
        }
    ) | RunnableLambda(
        lambda data: _invoke_merge_llm(data["formatted"])
    )


def build_parallel_agent_runnable(
    agent_runners: Dict[str, Any]
):

    branches = {}

    for intent, runner in agent_runners.items():

        branches[intent] = RunnableLambda(
            lambda _, r=runner: r()
        )

    return RunnableParallel(**branches)


def run_merge_runnable(
    user_message: str,
    agent_outputs: str
) -> Dict[str, Any]:

    if not is_ollama_available():

        return {
            "text": "",
            "parsed": {},
        }

    chain = build_merge_runnable()

    text = chain.invoke(
        {
            "user_message": user_message,
            "agent_outputs": agent_outputs,
        }
    )

    parsed = merge_output_parser.parse(text)

    return {
        "text": text,
        "parsed": parsed,
    }
