import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]

if str(_ROOT) not in sys.path:

    sys.path.insert(0, str(_ROOT))

from graphrag.builder.graph_builder import GraphBuilder


def main():

    store = GraphBuilder().build()

    print(
        json.dumps(
            store.to_dict(),
            indent=2,
            default=str,
        )
    )


if __name__ == "__main__":

    main()
