from typing import Any, Dict, Optional

from agents.graph.graph_prompt import build_graph_context_prompt
from graphrag.builder.graph_builder import GraphBuilder
from graphrag.builder.query_router import QueryRouter, SearchMode


def infer_search_mode(message: str) -> str:

    normalized = message.lower()

    if any(
        phrase in normalized
        for phrase in (
            "major theme",
            "sprint theme",
            "communities",
            "overall",
        )
    ):

        return SearchMode.GLOBAL.value

    if any(
        phrase in normalized
        for phrase in (
            "related to",
            "how is",
            "connection",
            "drift",
        )
    ):

        return SearchMode.DRIFT.value

    if any(
        phrase in normalized
        for phrase in (
            "who owns",
            "which task",
            "lookup",
        )
    ):

        return SearchMode.LOCAL.value

    return SearchMode.LOCAL.value


def run_graph_agent(
    message: str,
    graph_context: Optional[Dict[str, Any]] = None,
    mode: Optional[str] = None,
    rebuild: bool = False,
) -> Dict[str, Any]:

    builder = GraphBuilder()

    store = builder.store

    if rebuild or not store.entities:

        builder.build()

    search_mode = mode or infer_search_mode(message)

    if graph_context and graph_context.get("mode"):

        search_mode = graph_context["mode"]

    router = QueryRouter(store)

    result = router.route(message, search_mode)

    prompt = build_graph_context_prompt(result)

    traversal = _default_traversal(store, result)

    return {
        "intent": "graph",
        "response": _summarize_graph_result(result, message),
        "graph_mode": result.get("mode", search_mode),
        "entities": result.get("entities", []),
        "relations": _format_relations(
            result.get("relations", []),
            store,
        ),
        "communities": result.get("communities", []),
        "graph_paths": result.get("graph_paths", []),
        "paths": result.get("paths", []),
        "community_summary": result.get("community_summary", ""),
        "traversal": traversal,
        "graph_prompt": prompt,
        "entity_count": len(store.entities),
        "relation_count": len(store.relations),
    }


def _format_relations(
    relations,
    store=None,
) -> list:

    from graphrag.builder.graph_store import get_graph_store

    graph = store or get_graph_store()

    formatted = []

    for rel in relations:

        src = graph.entities.get(rel.get("source"), {})

        tgt = graph.entities.get(rel.get("target"), {})

        formatted.append(
            {
                "source": rel.get("source"),
                "target": rel.get("target"),
                "source_name": src.get("name", rel.get("source")),
                "target_name": tgt.get("name", rel.get("target")),
                "relation": rel.get("relation"),
            }
        )

    return formatted


def _summarize_graph_result(
    result: Dict[str, Any],
    message: str,
) -> str:

    mode = result.get("mode", "local")

    entity_count = len(result.get("entities", []))

    path = result.get("paths", [""])[0] if result.get("paths") else ""

    summary = result.get("community_summary", "")

    parts = [
        f"GraphRAG {mode.upper()} search found {entity_count} relevant entities."
    ]

    if path:

        parts.append(f"Path: {path}")

    if summary:

        parts.append(summary)

    if not path and not summary and entity_count:

        names = [
            f"{e.get('type')}:{e.get('name')}"
            for e in result.get("entities", [])[:3]
        ]

        parts.append(f"Top matches: {', '.join(names)}")

    return " ".join(parts)


def _default_traversal(
    store,
    result: Dict[str, Any],
) -> list:

    for preferred in ("Developer", "Task", "Risk", "Sprint"):

        for entity in store.entities.values():

            if entity.get("type") == preferred:

                path = store.find_paths(entity["id"], max_depth=4)

                if path and path[0]:

                    return path[0]

    entities = result.get("entities", [])

    if entities:

        path = store.find_paths(
            entities[0]["id"],
            max_depth=4,
        )

        if path:

            return path[0]

    return []
