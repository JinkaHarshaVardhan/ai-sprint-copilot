import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]

if str(_ROOT) not in sys.path:

    sys.path.insert(0, str(_ROOT))

from graphrag.builder.graph_builder import GraphBuilder
from graphrag.builder.graph_store import get_graph_store


def main():

    store = get_graph_store()

    if not store.entities:

        GraphBuilder().build()

    store = get_graph_store()

    print(f"Entities: {len(store.entities)}")

    for entity in store.entities.values():

        print(f"  [{entity['type']}] {entity['name']}")

    print(f"\nRelations: {len(store.relations)}")

    for rel in store.relations[:30]:

        print(
            f"  {rel['source']} --{rel['relation']}--> {rel['target']}"
        )

    print(f"\nCommunities: {len(store.communities)}")

    for community in store.communities.values():

        print(
            f"  {community['label']}: "
            f"{len(community.get('members', []))} members"
        )


if __name__ == "__main__":

    main()
