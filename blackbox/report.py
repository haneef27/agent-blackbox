"""Render incidents from a hash-chained Blackbox log as Markdown."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .incidents import build_incidents, render_markdown


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="blackbox-report", description="Incident report from a Blackbox log")
    parser.add_argument("log", help="path to the hash-chained log file")
    args = parser.parse_args(argv)

    entries = [json.loads(line) for line in Path(args.log).read_text(encoding="utf-8").splitlines() if line.strip()]
    incidents = build_incidents(entries)
    if not incidents:
        print("No incidents. All actions allowed.")
        return 0
    for incident in incidents:
        print(render_markdown(incident))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
