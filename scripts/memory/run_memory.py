import argparse
import json
import sys

import requests


DEFAULT_BASE = "http://127.0.0.1:8000"


def main():

    parser = argparse.ArgumentParser(
        description="Manual memory API helper."
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    add_parser = subparsers.add_parser(
        "add",
        help="POST /memory"
    )

    add_parser.add_argument(
        "message",
        help="Message to store"
    )

    add_parser.add_argument(
        "--mode",
        default="llm",
        choices=["llm", "rule"]
    )

    subparsers.add_parser(
        "history",
        help="GET /memory/history"
    )

    subparsers.add_parser(
        "clear",
        help="DELETE /memory/clear"
    )

    parser.add_argument(
        "--base",
        default=DEFAULT_BASE,
        help="API base URL"
    )

    args = parser.parse_args()

    try:

        if args.command == "add":

            response = requests.post(
                f"{args.base}/memory",
                json={
                    "message": args.message
                },
                params={
                    "mode": args.mode
                },
                timeout=180
            )

        elif args.command == "history":

            response = requests.get(
                f"{args.base}/memory/history",
                timeout=30
            )

        else:

            response = requests.delete(
                f"{args.base}/memory/clear",
                timeout=30
            )

        response.raise_for_status()

        print(
            json.dumps(
                response.json(),
                indent=2
            )
        )

    except requests.RequestException as error:

        print(f"Request failed: {error}", file=sys.stderr)

        sys.exit(1)


if __name__ == "__main__":

    main()
