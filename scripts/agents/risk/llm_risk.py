import json

from scripts.integrations.llm.llm_client import (
    generate_response,
    parse_sections
)

SYSTEM_PROMPT = """
You are an engineering risk analyst.
Explain sprint risks based on rule-based alerts.
Respond with exactly these sections:

RISK:
(2-3 sentences explaining the risk situation)

PRIORITY:
(one line: highest priority focus area)

RECOMMENDATIONS:
(2-4 actionable mitigation steps)
""".strip()


def enhance_risk(rule_output):

    user_prompt = (
        "Rule-based risk assessment:\n"
        f"{json.dumps(rule_output, indent=2)}"
    )

    text = generate_response(
        SYSTEM_PROMPT,
        user_prompt
    )

    sections = parse_sections(text)

    enhanced = dict(rule_output)

    enhanced["risk_explanation"] = (
        sections["risk_explanation"]
        or sections["narrative"]
        or text
    )

    enhanced["priority"] = sections["priority"]

    enhanced["recommendations"] = (
        sections["recommendations"]
    )

    return enhanced
