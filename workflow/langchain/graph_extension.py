"""LangChain GraphRAG extension — additive helpers only."""

from typing import Any, Dict, List


class GraphPromptTemplate:

    template = (
        "Graph context for query: {query}\n"
        "Mode: {mode}\n"
        "Entities: {entities}\n"
        "Relations: {relations}\n"
        "Community summary: {summary}\n"
    )

    def format(self, graph_context: Dict[str, Any], query: str) -> str:

        entities = ", ".join(
            f"{e.get('type')}:{e.get('name')}"
            for e in graph_context.get("entities", [])[:8]
        )

        relations = ", ".join(
            f"{r.get('source')}->{r.get('relation')}->{r.get('target')}"
            for r in graph_context.get("relations", [])[:8]
        )

        return self.template.format(
            query=query,
            mode=graph_context.get("graph_mode", "local"),
            entities=entities or "none",
            relations=relations or "none",
            summary=graph_context.get("community_summary", ""),
        )


class GraphRunnable:

    def invoke(self, inputs: Dict[str, Any]) -> Dict[str, Any]:

        template = GraphPromptTemplate()

        prompt = template.format(
            inputs.get("graph_context", {}),
            inputs.get("query", ""),
        )

        return {
            "graph_prompt": prompt,
            "parsed": CommunityParser().parse(
                inputs.get("graph_context", {})
            ),
        }


class CommunityParser:

    def parse(self, graph_context: Dict[str, Any]) -> List[str]:

        return [
            c.get("label", c.get("id", ""))
            for c in graph_context.get("communities", [])
        ]


class PathParser:

    def parse(self, graph_context: Dict[str, Any]) -> List[str]:

        return graph_context.get("paths", [])


def merge_graph_output(
    core: Dict[str, Any],
    graph_context: Dict[str, Any],
) -> Dict[str, Any]:

    merged = dict(core)

    merged["graphrag"] = graph_context

    if graph_context.get("graph_response"):

        merged.setdefault(
            "graph_insight",
            graph_context["graph_response"],
        )

    return merged
