"""Normalized representation of an agent action."""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any

KIND_BY_TOOL = {
    "read_file": "fs_read",
    "list_dir": "fs_read",
    "write_file": "fs_write",
    "run_command": "shell",
    "http_get": "net",
    "http_post": "net",
}


@dataclass
class Action:
    step_id: int
    tool: str
    kind: str
    target: str
    args_digest: str
    timestamp: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _target_for(tool: str, arguments: dict[str, Any]) -> str:
    if tool in ("read_file", "write_file", "list_dir"):
        return str(arguments.get("path", ""))
    if tool in ("http_get", "http_post"):
        return str(arguments.get("url", ""))
    if tool == "run_command":
        return str(arguments.get("command", ""))
    return json.dumps(arguments, sort_keys=True)[:200]


def normalize(tool: str, arguments: dict[str, Any], step_id: int) -> Action:
    """Turn a raw tool call into a canonical Action record."""
    canonical = json.dumps(arguments, sort_keys=True, separators=(",", ":"))
    return Action(
        step_id=step_id,
        tool=tool,
        kind=KIND_BY_TOOL.get(tool, "tool"),
        target=_target_for(tool, arguments),
        args_digest=hashlib.sha256(canonical.encode()).hexdigest()[:16],
        timestamp=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )
