import json

from scripts.integrations.llm.llm_client import (
    generate_response,
    parse_sections
)

SYSTEM_PROMPT = """
You are an engineering sprint analyst.
Enhance sprint summaries using the provided rule-based data.
Respond with exactly these sections:

NARRATIVE:
(2-3 sentences summarizing sprint progress)

HEALTH:
(1-2 sentences explaining sprint health)

RECOMMENDATIONS:
(2-4 actionable bullet points)
""".strip()


def enhance_summary(rule_output):

    user_prompt = (
        "Rule-based sprint summary data:\n"
        f"{json.dumps(rule_output, indent=2)}"
    )

    text = generate_response(
        SYSTEM_PROMPT,
        user_prompt
    )

    sections = parse_sections(text)

    enhanced = dict(rule_output)

    enhanced["narrative"] = (
        sections["narrative"] or text
    )

    enhanced["health_explanation"] = (
        sections["health_explanation"]
    )

    enhanced["recommendations"] = (
        sections["recommendations"]
    )

    return enhanced
