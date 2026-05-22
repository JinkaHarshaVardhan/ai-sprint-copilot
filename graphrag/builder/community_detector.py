from typing import Any, Dict, List

from graphrag.builder.graph_store import COMMUNITY_TYPES, GraphStore

COMMUNITY_KEYWORDS = {
    "backend": (
        "api",
        "server",
        "database",
        "backend",
        "divide",
        "operation",
        "subtraction",
        "addition",
    ),
    "frontend": (
        "ui",
        "frontend",
        "theme",
        "display",
        "css",
        "react",
    ),
    "testing": (
        "test",
        "pytest",
        "qa",
        "coverage",
        "bug",
    ),
    "risk": (
        "risk",
        "blocker",
        "overdue",
        "delay",
        "stale",
    ),
    "research": (
        "research",
        "spike",
        "investigate",
        "cnn",
        "training",
        "model",
    ),
    "support": (
        "support",
        "help",
        "docs",
        "documentation",
        "standup",
    ),
}


def detect_communities(store: GraphStore) -> List[Dict[str, Any]]:

    buckets: Dict[str, List[str]] = {
        c: [] for c in COMMUNITY_TYPES
    }

    for entity_id, entity in store.entities.items():

        text = (
            f"{entity.get('name', '')} "
            f"{entity.get('type', '')} "
            f"{entity.get('alert_type', '')}"
        ).lower()

        assigned = "support"

        for community, keywords in COMMUNITY_KEYWORDS.items():

            if any(kw in text for kw in keywords):

                assigned = community

                break

        buckets[assigned].append(entity_id)

        entity["community"] = assigned

    communities = []

    for community_id, members in buckets.items():

        if not members:

            continue

        store.set_community(
            community_id,
            community_id.title(),
            members,
        )

        communities.append(
            store.communities[community_id]
        )

    return communities
