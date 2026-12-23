"""Command-line entry point for the Agent Blackbox proxy."""
from __future__ import annotations

import argparse
import os
import shlex
from pathlib import Path

from .judge import LlmJudge
from .logchain import LogChain
from .policy import PolicyEngine
from .prefilter import Prefilter
from .proxy import Proxy


def _load_dotenv(path: str = ".env") -> None:
    """Minimal .env loader (no dependency): KEY=VALUE lines, never overrides."""
    env_file = Path(path)
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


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
    parser.add_argument(
        "--mission",
        default="",
        help="what the agent was hired to do; used by the semantic judge",
    )
    args = parser.parse_args(argv)

    _load_dotenv()
    policy = PolicyEngine(allowed_hosts=args.allow_host or None)
    chain = LogChain(args.log)
    judge = LlmJudge()
    prefilter = Prefilter()
    return Proxy(
        shlex.split(args.upstream), policy, chain, judge=judge, prefilter=prefilter, mission=args.mission
    ).run()


if __name__ == "__main__":
    raise SystemExit(main())
