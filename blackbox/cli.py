"""Command-line entry point for the Agent Blackbox proxy."""
from __future__ import annotations

import argparse
import shlex

from .logchain import LogChain
from .policy import PolicyEngine
from .proxy import Proxy


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="blackbox", description="Runtime security proxy for AI agents"
    )
    parser.add_argument("--upstream", required=True, help="command that starts the MCP tools server")
    parser.add_argument("--log", default="logs/blackbox.jsonl", help="path of the hash-chained event log")
    parser.add_argument(
        "--allow-host",
        action="append",
        default=[],
        help="host allowed for network egress (repeatable)",
    )
    args = parser.parse_args(argv)

    policy = PolicyEngine(allowed_hosts=args.allow_host or None)
    chain = LogChain(args.log)
    return Proxy(shlex.split(args.upstream), policy, chain).run()


if __name__ == "__main__":
    raise SystemExit(main())
