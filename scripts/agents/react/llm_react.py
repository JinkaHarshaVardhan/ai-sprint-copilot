import json

from scripts.integrations.llm.llm_client import (
    generate_response,
    parse_sections
)

SYSTEM_PROMPT = """
You are an engineering intelligence assistant.
Refine ReAct agent answers using the trace and rule-based answer.
Respond with exactly these sections:

NARRATIVE:
(2-3 sentences of context)

RECOMMENDATIONS:
(1-3 actionable suggestions)

REFINED_ANSWER:
(clear, concise final answer for the user)
""".strip()


def enhance_react(rule_output):

    base = dict(rule_output)

    base["rule_answer"] = rule_output["answer"]

    try:

        user_prompt = (
            "ReAct result:\n"
            f"{json.dumps(rule_output, indent=2)}"
        )

        text = generate_response(
            SYSTEM_PROMPT,
            user_prompt
        )

    except Exception:

        base["narrative"] = ""
        base["recommendations"] = ""

        return base

    sections = parse_sections(text)

    base["narrative"] = sections["narrative"]

    base["recommendations"] = sections["recommendations"]

    refined = sections["refined_answer"]

    if refined:

        base["refined_answer"] = refined

        base["answer"] = refined

    return base
