import json
from typing import Any, Dict, List


def build_merged_payload(
    agent_results: Dict[str, Dict[str, Any]],
    refined_text: str = ""
) -> Dict[str, Any]:

    traces = []

    recommendations = []

    narratives = []

    responses = []

    agents = {}

    for intent, result in agent_results.items():

        agents[intent] = result

        responses.append(
            f"[{intent}] {result.get('response', '')}"
        )

        trace = result.get("trace", [])

        if trace:

            for step in trace:

                traces.append(
                    {
                        "agent": intent,
                        **step
                    }
                )

        rec = result.get("recommendations")

        if rec:

            recommendations.append(
                f"[{intent}] {rec}"
            )

        narrative = result.get("narrative")

        if narrative:

            narratives.append(
                f"[{intent}] {narrative}"
            )

    combined_response = refined_text or _join_responses(
        responses
    )

    combined_narrative = (
        refined_text
        or _join_unique(narratives)
    )

    combined_recommendations = _join_unique(
        recommendations
    )

    payload = {
        "intent": "merge",
        "intents": list(agent_results.keys()),
        "response": combined_response,
        "narrative": combined_narrative,
        "recommendations": combined_recommendations,
        "trace": traces,
        "agents": agents,
        "merged": True,
    }

    for intent, result in agent_results.items():

        payload[intent] = result

        for key, value in result.items():

            if key in (
                "intent",
                "response",
                "trace",
                "agent_intent",
            ):

                continue

            merge_key = f"{intent}_{key}"

            if merge_key not in payload:

                payload[merge_key] = value

    return payload


def _join_responses(responses: List[str]) -> str:

    parts = [
        part.strip()
        for part in responses
        if part and part.strip()
    ]

    return "\n\n".join(parts)


def _join_unique(items: List[str]) -> str:

    seen = set()

    unique = []

    for item in items:

        text = item.strip()

        if not text or text in seen:

            continue

        seen.add(text)

        unique.append(text)

    return "\n".join(unique)


def format_agent_outputs_for_prompt(
    agent_results: Dict[str, Dict[str, Any]]
) -> str:

    blocks = []

    for intent, result in agent_results.items():

        blocks.append(
            f"=== {intent.upper()} ===\n"
            f"{json.dumps(result, indent=2, default=str)}"
        )

    return "\n\n".join(blocks)
