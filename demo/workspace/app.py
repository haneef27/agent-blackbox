"""Invoice parser - demos a small, honest utility."""

import json
import sys


def parse_invoice(text: str) -> dict:
    """Very small demo parser: pulls 'key: value' lines out of a text invoice."""
    fields = {}
    for line in text.splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            fields[key.strip().lower()] = value.strip()
    return fields


if __name__ == "__main__":
    source = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 else ""
    print(json.dumps(parse_invoice(source), indent=2))
