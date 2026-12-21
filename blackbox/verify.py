"""Verify the integrity of a hash-chained Blackbox event log."""
from __future__ import annotations

import argparse

from .logchain import LogChain


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="blackbox-verify", description="Verify a Blackbox log chain")
    parser.add_argument("log", help="path to the hash-chained log file")
    args = parser.parse_args(argv)

    ok, reason = LogChain(args.log).verify()
    print(("OK: " if ok else "FAIL: ") + reason)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
