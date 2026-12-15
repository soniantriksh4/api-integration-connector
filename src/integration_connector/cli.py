import argparse
import json
import logging
import os
import sys

from .client import RestConnector


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="REST API integration connector")
    subparsers = parser.add_subparsers(dest="command", required=True)

    users = subparsers.add_parser("users", help="Fetch users")
    users.add_argument("--limit", type=int, default=10)
    users.add_argument("--page-size", type=int, default=10)
    return parser


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    args = build_parser().parse_args(argv)
    base_url = os.getenv("API_BASE_URL", "https://jsonplaceholder.typicode.com")
    token = os.getenv("API_TOKEN")

    connector = RestConnector(base_url=base_url, token=token)
    if args.command == "users":
        users = list(
            connector.get_paginated(
                "users",
                limit=args.limit,
                page_size=args.page_size,
            )
        )
        normalized = [
            {
                "external_id": str(user["id"]),
                "name": user["name"],
                "email": user["email"],
            }
            for user in users
        ]
        print(json.dumps(normalized, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
