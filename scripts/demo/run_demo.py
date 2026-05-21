import argparse
import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]

if str(_ROOT) not in sys.path:

    sys.path.insert(0, str(_ROOT))

from workflow.langgraph.graph_builder import run_chat_graph


DEMO_QUESTIONS = [
    "What is sprint status and risks?",
    "Generate standup and remaining tasks",
    "Show risks and team activity",
    "Status plus blockers",
    "What is sprint status?",
]


def main():

    parser = argparse.ArgumentParser(
        description="Run Sprint 3 demo questions through /chat graph."
    )

    parser.add_argument(
        "question",
        nargs="?",
        help="Single question (optional)"
    )

    parser.add_argument(
        "--mode",
        default="llm",
        choices=["llm", "rule"],
        help="Agent mode"
    )

    parser.add_argument(
        "--all",
        action="store_true",
        help="Run all built-in demo questions"
    )

    args = parser.parse_args()

    questions = DEMO_QUESTIONS if args.all else [
        args.question or DEMO_QUESTIONS[0]
    ]

    for index, question in enumerate(questions, start=1):

        print(f"\n{'=' * 60}")

        print(f"Demo {index}: {question}")

        print("=" * 60)

        try:

            result = run_chat_graph(
                question,
                mode=args.mode
            )

            print(
                json.dumps(
                    result,
                    indent=2,
                    default=str
                )
            )

            a2a = result.get("a2a")

            if a2a:

                print("\n--- A2A Observatory ---")

                print("Flow:", " → ".join(a2a.get("flow", [])))

                print(
                    "Tasks:",
                    len(a2a.get("tasks", [])),
                )

                print(
                    "LangGraph:",
                    a2a.get("langgraph_trace", []),
                )

                print(
                    "LangChain:",
                    a2a.get("langchain_trace", []),
                )

        except Exception as error:

            print(
                f"Demo failed: {error}",
                file=sys.stderr
            )

            sys.exit(1)


if __name__ == "__main__":

    main()
