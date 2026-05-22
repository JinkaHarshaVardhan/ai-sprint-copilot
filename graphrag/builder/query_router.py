from enum import Enum
from typing import Any, Dict, List, Optional

from graphrag.builder.embedding_manager import search_entities
from graphrag.builder.graph_store import GraphStore, get_graph_store


class SearchMode(str, Enum):

    LOCAL = "local"

    GLOBAL = "global"

    DRIFT = "drift"

    BASIC = "basic"


class QueryRouter:

    def __init__(self, store: Optional[GraphStore] = None):

        self.store = store or get_graph_store()

    def route(
        self,
        query: str,
        mode: str = "local",
    ) -> Dict[str, Any]:

        normalized = (mode or "local").lower()

        if normalized == SearchMode.GLOBAL.value:

            return self.global_search(query)

        if normalized == SearchMode.DRIFT.value:

            return self.drift_search(query)

        if normalized == SearchMode.BASIC.value:

            return self.basic_search(query)

        return self.local_search(query)

    def local_search(self, query: str) -> Dict[str, Any]:

        matches = search_entities(self.store, query, limit=5)

        paths = []

        graph_paths = []

        for entity in matches[:2]:

            eid = entity["id"]

            for path in self.store.find_paths(eid, max_depth=4):

                graph_paths.append(path)

                if len(path) >= 2:

                    paths.append(
                        self._format_path(path)
                    )

        return {
            "mode": SearchMode.LOCAL.value,
            "entities": matches,
            "relations": self._relations_for(matches),
            "communities": [],
            "graph_paths": graph_paths[:5],
            "paths": paths[:5],
            "community_summary": "",
        }

    def global_search(self, query: str) -> Dict[str, Any]:

        communities = list(self.store.communities.values())

        query_lower = query.lower()

        matched = []

        for community in communities:

            label = community.get("label", "").lower()

            summary = community.get("summary", "").lower()

            if (
                label in query_lower
                or any(
                    kw in summary
                    for kw in query_lower.split()
                    if len(kw) > 3
                )
                or not query_lower.strip()
            ):

                matched.append(community)

        if not matched:

            matched = communities

        summaries = [
            c.get("summary", "")
            for c in matched
        ]

        members = []

        for community in matched[:4]:

            for mid in community.get("members", [])[:5]:

                entity = self.store.entities.get(mid)

                if entity:

                    members.append(entity)

        return {
            "mode": SearchMode.GLOBAL.value,
            "entities": members[:15],
            "relations": self._relations_for(members),
            "communities": matched,
            "graph_paths": [],
            "paths": [],
            "community_summary": " ".join(summaries),
        }

    def drift_search(self, query: str) -> Dict[str, Any]:

        local = self.local_search(query)

        global_result = self.global_search(query)

        merged_entities = {
            e["id"]: e
            for e in local["entities"] + global_result["entities"]
        }

        entities = list(merged_entities.values())

        graph_paths = local.get("graph_paths", [])

        for entity in entities[:1]:

            for path in self.store.find_paths(
                entity["id"],
                max_depth=5,
            ):

                graph_paths.append(path)

        return {
            "mode": SearchMode.DRIFT.value,
            "entities": entities,
            "relations": self._relations_for(entities),
            "communities": global_result["communities"],
            "graph_paths": graph_paths[:8],
            "paths": local.get("paths", []),
            "community_summary": global_result.get(
                "community_summary",
                "",
            ),
        }

    def basic_search(self, query: str) -> Dict[str, Any]:

        matches = search_entities(self.store, query, limit=8)

        return {
            "mode": SearchMode.BASIC.value,
            "entities": matches,
            "relations": [],
            "communities": [],
            "graph_paths": [],
            "paths": [],
            "community_summary": "",
        }

    def _relations_for(
        self,
        entities: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:

        ids = {e["id"] for e in entities}

        return [
            rel
            for rel in self.store.relations
            if rel["source"] in ids or rel["target"] in ids
        ]

    def _format_path(
        self,
        path: List[Dict[str, Any]],
    ) -> str:

        parts = []

        for step in path:

            entity = step.get("entity", {})

            parts.append(
                entity.get("name", entity.get("id", "?"))
            )

        return " → ".join(parts)
