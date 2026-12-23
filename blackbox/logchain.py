"""Append-only, hash-chained event log.

Each entry commits to the previous entry's hash, so any edit to history is
detectable by re-verification: tamper-evident evidence, not a chat transcript.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Iterator

GENESIS = "0" * 64


class LogChainError(Exception):
    """Raised when the log cannot be read as a chain (e.g. unparseable line)."""


def _canonical(entry: dict[str, Any]) -> str:
    payload = {k: entry[k] for k in ("seq", "prev", "event")}
    return json.dumps(payload, sort_keys=True, separators=(",", ":"))


class LogChain:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _entries(self) -> Iterator[dict[str, Any]]:
        if not self.path.exists():
            return
        with self.path.open(encoding="utf-8") as fh:
            for line_number, line in enumerate(fh, start=1):
                line = line.strip()
                if not line:
                    continue
                try:
                    yield json.loads(line)
                except json.JSONDecodeError as exc:
                    raise LogChainError(f"unparseable entry at line {line_number}: {exc}") from exc

    def last(self) -> dict[str, Any] | None:
        last = None
        for entry in self._entries():
            last = entry
        return last

    def append(self, event: dict[str, Any]) -> dict[str, Any]:
        last = self.last()
        seq = 0 if last is None else last["seq"] + 1
        prev = GENESIS if last is None else last["hash"]
        entry: dict[str, Any] = {"seq": seq, "prev": prev, "event": event}
        entry["hash"] = hashlib.sha256((prev + _canonical(entry)).encode()).hexdigest()
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, sort_keys=True) + "\n")
        return entry

    def verify(self) -> tuple[bool, str]:
        prev = GENESIS
        try:
            for expected_seq, entry in enumerate(self._entries()):
                if entry.get("seq") != expected_seq:
                    return False, f"sequence break at entry {expected_seq}"
                if entry.get("prev") != prev:
                    return False, f"chain break at entry {expected_seq}"
                digest = hashlib.sha256((prev + _canonical(entry)).encode()).hexdigest()
                if entry.get("hash") != digest:
                    return False, f"hash mismatch at entry {expected_seq} (tampered)"
                prev = entry["hash"]
        except LogChainError as exc:
            return False, str(exc)
        return True, "chain intact"
