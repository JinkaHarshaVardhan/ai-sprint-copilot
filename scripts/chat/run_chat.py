import argparse
import json
import sys

import requests


DEFAULT_URL = "http://127.0.0.1:8000/chat"


def main():

    parser = argparse.ArgumentParser(
        description="Send a manual POST /chat request."
    )

    parser.add_argument(
        "message",
        nargs="?",
        default="What is sprint status?",
        help="Chat message to send"
    )

    parser.add_argument(
        "--url",
        default=DEFAULT_URL,
        help="Chat endpoint URL"
    )

    parser.add_argument(
        "--mode",
        default="llm",
        choices=["llm", "rule"],
        help="Agent mode (default: llm)"
    )

    args = parser.parse_args()

    try:

        response = requests.post(
            args.url,
            json={
                "message": args.message
            },
            params={
                "mode": args.mode
            },
            timeout=180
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
