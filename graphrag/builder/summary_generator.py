from typing import Any, Dict, List

from graphrag.builder.graph_store import GraphStore


def generate_community_summaries(
    store: GraphStore,
) -> Dict[str, str]:

    summaries = {}

    for community_id, community in store.communities.items():

        members = community.get("members", [])

        names = []

        for mid in members[:8]:

            entity = store.entities.get(mid)

            if entity:

                names.append(
                    f"{entity.get('type')}: {entity.get('name')}"
                )

        label = community.get("label", community_id)

        summaries[community_id] = (
            f"Community '{label}' includes {len(members)} entities. "
            f"Key items: {', '.join(names) if names else 'none'}."
        )

        community["summary"] = summaries[community_id]

    return summaries
