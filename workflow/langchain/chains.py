from langchain_core.runnables import RunnableLambda, RunnableSequence

from scripts.integrations.llm.llm_client import generate_response
from workflow.langchain.parsers import merge_output_parser
from workflow.langchain.prompts import MERGE_REFINE_PROMPT


def _build_prompt(inputs: dict) -> str:

    return MERGE_REFINE_PROMPT.format(
        user_message=inputs["user_message"],
        agent_outputs=inputs["agent_outputs"],
    )


def _run_llm(prompt_text: str) -> str:

    return generate_response(
        "You are a sprint merge assistant.",
        prompt_text
    )


def _parse_output(text: str) -> dict:

    return merge_output_parser.parse(text)


def build_merge_refine_chain():

    return RunnableSequence(
        RunnableLambda(_build_prompt),
        RunnableLambda(_run_llm),
        RunnableLambda(_parse_output),
    )


def run_merge_refine_chain(
    user_message: str,
    agent_outputs: str
) -> dict:

    chain = build_merge_refine_chain()

    prompt_text = MERGE_REFINE_PROMPT.format(
        user_message=user_message,
        agent_outputs=agent_outputs,
    )

    text = _run_llm(prompt_text)

    return _parse_output(text)
