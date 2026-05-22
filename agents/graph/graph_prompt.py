GRAPH_SYSTEM_PROMPT = """
You are the GraphAgent for AI Sprint Copilot.
Use knowledge graph entities, relations, communities, and paths to answer sprint questions.
Prioritize graph evidence over speculation.
""".strip()


def build_graph_context_prompt(graph_context: dict) -> str:

    entities = graph_context.get("entities", [])[:10]

    relations = graph_context.get("relations", [])[:10]

    communities = graph_context.get("communities", [])[:5]

    paths = graph_context.get("paths", [])[:5]

    lines = [GRAPH_SYSTEM_PROMPT, "", "Entities:"]

    for entity in entities:

        lines.append(
            f"- {entity.get('type')}: {entity.get('name')}"
        )

    lines.append("\nRelations:")

    for rel in relations:

        lines.append(
            f"- {rel.get('source')} {rel.get('relation')} {rel.get('target')}"
        )

    lines.append("\nCommunities:")

    for community in communities:

        lines.append(
            f"- {community.get('label')}: {community.get('summary', '')}"
        )

    if paths:

        lines.append("\nGraph paths:")

        for path in paths:

            lines.append(f"- {path}")

    summary = graph_context.get("community_summary", "")

    if summary:

        lines.append(f"\nCommunity summary: {summary}")

    return "\n".join(lines)
