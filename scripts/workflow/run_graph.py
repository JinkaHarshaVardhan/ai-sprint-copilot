import argparse
import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]

if str(_ROOT) not in sys.path:

    sys.path.insert(0, str(_ROOT))

from workflow.langgraph.graph_builder import run_chat_graph


def main():

    parser = argparse.ArgumentParser(
        description="Run the LangGraph chat workflow."
    )

    parser.add_argument(
        "message",
        nargs="?",
        default="What is sprint status?",
        help="User message"
    )

    parser.add_argument(
        "--mode",
        default="llm",
        choices=["llm", "rule"],
        help="Agent mode (default: llm)"
    )

    args = parser.parse_args()

    try:

        result = run_chat_graph(
            args.message,
            mode=args.mode
        )

        print(
            json.dumps(
                result,
                indent=2
            )
        )

    except Exception as error:

        print(f"Graph execution failed: {error}", file=sys.stderr)

        sys.exit(1)


if __name__ == "__main__":

    main()
