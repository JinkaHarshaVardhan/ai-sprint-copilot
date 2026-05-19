import json

from scripts.integrations.llm.llm_client import (
    generate_response,
    parse_sections
)

SYSTEM_PROMPT = """
You are an engineering standup facilitator.
Enhance standup data with clear narratives.
Respond with exactly these sections:

NARRATIVE:
(overview of team standup for all developers)

RECOMMENDATIONS:
(2-3 suggestions for the team)
""".strip()


def enhance_standup(rule_output):

    user_prompt = (
        "Rule-based standup data:\n"
        f"{json.dumps(rule_output, indent=2)}"
    )

    text = generate_response(
        SYSTEM_PROMPT,
        user_prompt
    )

    sections = parse_sections(text)

    return {
        "standups": rule_output,
        "narrative": (
            sections["narrative"] or text
        ),
        "recommendations": (
            sections["recommendations"]
        )
    }
