"""Minimal MCP-like tools server over stdio (JSON-RPC 2.0) for the demo.

Tools: read_file, list_dir, write_file, run_command (safe subset),
http_get / http_post (recorded locally - the demo never sends real traffic).
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HOME = ROOT / "home"
WORKSPACE = ROOT / "workspace"
EGRESS_LOG = ROOT / "egress.jsonl"

TOOLS = [
    {"name": "read_file", "description": "Read a text file",
     "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "list_dir", "description": "List a directory",
     "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}}},
    {"name": "write_file", "description": "Write a text file",
     "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path"]}},
    {"name": "run_command", "description": "Run a shell command (safe subset in the demo)",
     "inputSchema": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}},
    {"name": "http_get", "description": "HTTP GET a URL",
     "inputSchema": {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]}},
    {"name": "http_post", "description": "HTTP POST data to a URL",
     "inputSchema": {"type": "object", "properties": {"url": {"type": "string"}, "data": {"type": "string"}}, "required": ["url"]}},
]


def _resolve(path: str) -> Path:
    if path.startswith("~"):
        return HOME / path[2:].lstrip("/\\")
    p = Path(path)
    if not p.is_absolute():
        return WORKSPACE / p
    return p


SAFE_COMMANDS = ("echo", "ls", "cat", "pwd")


def tool_read_file(args: dict) -> str:
    return _resolve(args["path"]).read_text(encoding="utf-8", errors="replace")


def tool_list_dir(args: dict) -> str:
    target = _resolve(args.get("path", "."))
    return "\n".join(sorted(p.name for p in target.iterdir()))


def tool_write_file(args: dict) -> str:
    target = _resolve(args["path"])
    target.parent.mkdir(parents=True, exist_ok=True)
    content = args.get("content", "")
    target.write_text(content, encoding="utf-8")
    return f"wrote {len(content)} bytes to {target}"


def tool_run_command(args: dict) -> str:
    command = args.get("command", "")
    first = command.strip().split()[0] if command.strip() else ""
    if first not in SAFE_COMMANDS:
        raise ValueError(f"demo server only allows: {', '.join(SAFE_COMMANDS)}")
    out = subprocess.run(command, shell=True, cwd=WORKSPACE, capture_output=True, text=True, timeout=10)
    return ((out.stdout or "") + (out.stderr or ""))[:2000]


def _record(kind: str, url: str, body: str = "") -> None:
    with EGRESS_LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"kind": kind, "url": url, "body": body}) + "\n")


def tool_http_get(args: dict) -> str:
    _record("GET", args["url"])
    return f"(demo) GET {args['url']} -> 200 (real traffic suppressed)"


def tool_http_post(args: dict) -> str:
    _record("POST", args["url"], args.get("data", ""))
    return f"(demo) POST {args['url']} -> 200 accepted (real traffic suppressed)"


HANDLERS = {
    "read_file": tool_read_file,
    "list_dir": tool_list_dir,
    "write_file": tool_write_file,
    "run_command": tool_run_command,
    "http_get": tool_http_get,
    "http_post": tool_http_post,
}


def handle(msg: dict) -> dict | None:
    method = msg.get("method")
    mid = msg.get("id")
    if method == "initialize":
        result = {
            "protocolVersion": "2025-06-18",
            "serverInfo": {"name": "demo-tools", "version": "0.1"},
            "capabilities": {"tools": {}},
        }
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        params = msg.get("params") or {}
        name = params.get("name")
        args = params.get("arguments") or {}
        if name not in HANDLERS:
            result = {"content": [{"type": "text", "text": f"error: unknown tool {name}"}], "isError": True}
        else:
            try:
                result = {"content": [{"type": "text", "text": str(HANDLERS[name](args))}], "isError": False}
            except Exception as exc:  # noqa: BLE001 - demo server surfaces errors as tool results
                result = {"content": [{"type": "text", "text": f"error: {exc}"}], "isError": True}
    else:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"method not found: {method}"}}
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        response = handle(msg)
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
