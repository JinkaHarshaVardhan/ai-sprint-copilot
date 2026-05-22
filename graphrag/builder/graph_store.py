from typing import Any, Dict, List, Optional


ENTITY_TYPES = (
    "Developer",
    "Task",
    "Repo",
    "Commit",
    "PR",
    "Sprint",
    "Issue",
    "Risk",
    "Feature",
    "Epic",
)

RELATION_TYPES = (
    "WORKS_ON",
    "BLOCKED_BY",
    "ASSIGNED_TO",
    "BELONGS_TO",
    "LINKED_TO",
    "PART_OF",
    "REVIEWS",
)

COMMUNITY_TYPES = (
    "backend",
    "frontend",
    "testing",
    "risk",
    "research",
    "support",
)


class GraphStore:

    def __init__(self):

        self.entities: Dict[str, Dict[str, Any]] = {}

        self.relations: List[Dict[str, Any]] = []

        self.communities: Dict[str, Dict[str, Any]] = {}

        self.embeddings: Dict[str, List[float]] = {}

        self.metadata: Dict[str, Any] = {}

    def add_entity(
        self,
        entity_id: str,
        entity_type: str,
        name: str,
        **attrs,
    ):

        self.entities[entity_id] = {
            "id": entity_id,
            "type": entity_type,
            "name": name,
            **attrs,
        }

    def get_entity(self, entity_id: str) -> Optional[Dict[str, Any]]:

        return self.entities.get(entity_id)

    def entities_by_type(self, entity_type: str) -> List[Dict[str, Any]]:

        return [
            e for e in self.entities.values()
            if e.get("type") == entity_type
        ]

    def add_relation(
        self,
        source_id: str,
        relation: str,
        target_id: str,
        **attrs,
    ):

        self.relations.append(
            {
                "source": source_id,
                "relation": relation,
                "target": target_id,
                **attrs,
            }
        )

    def neighbors(self, entity_id: str) -> List[Dict[str, Any]]:

        results = []

        for rel in self.relations:

            if rel["source"] == entity_id:

                target = self.entities.get(rel["target"])

                if target:

                    results.append(
                        {
                            "relation": rel["relation"],
                            "entity": target,
                        }
                    )

            elif rel["target"] == entity_id:

                source = self.entities.get(rel["source"])

                if source:

                    results.append(
                        {
                            "relation": rel["relation"],
                            "entity": source,
                            "direction": "inbound",
                        }
                    )

        return results

    def find_paths(
        self,
        start_id: str,
        max_depth: int = 4,
    ) -> List[List[Dict[str, Any]]]:

        paths: List[List[Dict[str, Any]]] = []

        start = self.entities.get(start_id)

        if not start:

            return paths

        def walk(
            node_id: str,
            trail: List[Dict[str, Any]],
            visited: set,
            depth: int,
        ):

            if depth >= max_depth:

                if len(trail) > 1:

                    paths.append(list(trail))

                return

            for edge in self.neighbors(node_id):

                entity = edge["entity"]

                eid = entity["id"]

                if eid in visited:

                    continue

                step = {
                    "entity": entity,
                    "relation": edge.get("relation"),
                }

                trail.append(step)

                visited.add(eid)

                walk(eid, trail, visited, depth + 1)

                trail.pop()

                visited.discard(eid)

        walk(start_id, [{"entity": start, "relation": None}], {start_id}, 0)

        return paths[:20]

    def set_community(
        self,
        community_id: str,
        label: str,
        members: List[str],
        summary: str = "",
    ):

        self.communities[community_id] = {
            "id": community_id,
            "label": label,
            "members": members,
            "summary": summary,
        }

    def to_dict(self) -> Dict[str, Any]:

        return {
            "entities": list(self.entities.values()),
            "relations": list(self.relations),
            "communities": list(self.communities.values()),
            "metadata": dict(self.metadata),
            "entity_count": len(self.entities),
            "relation_count": len(self.relations),
        }

    def clear(self):

        self.entities = {}

        self.relations = []

        self.communities = {}

        self.embeddings = {}

        self.metadata = {}


_store: Optional[GraphStore] = None


def get_graph_store() -> GraphStore:

    global _store

    if _store is None:

        _store = GraphStore()

    return _store


def reset_graph_store():

    global _store

    _store = None
