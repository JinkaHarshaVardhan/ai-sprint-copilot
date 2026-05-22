import argparse
import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]

if str(_ROOT) not in sys.path:

    sys.path.insert(0, str(_ROOT))

from agents.graph.graph_agent import run_graph_agent
from graphrag.builder.graph_builder import GraphBuilder


def main():

    parser = argparse.ArgumentParser(
        description="Query the sprint knowledge graph."
    )

    parser.add_argument(
        "question",
        nargs="?",
        default="What risks affect calculator tasks?",
    )

    parser.add_argument(
        "--mode",
        default="local",
        choices=["local", "global", "drift", "basic"],
    )

    args = parser.parse_args()

    GraphBuilder().build()

    result = run_graph_agent(
        args.question,
        mode=args.mode,
    )

    print(
        json.dumps(
            result,
            indent=2,
            default=str,
        )
    )


if __name__ == "__main__":

    main()
