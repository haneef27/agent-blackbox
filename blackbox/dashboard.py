"""Zero-dependency live dashboard for Agent Blackbox (stdlib http.server)."""
from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from .incidents import build_incidents
from .logchain import LogChain

INDEX = Path(__file__).resolve().parent.parent / "dashboard" / "index.html"


def read_entries(log_path: Path) -> list[dict]:
    if not log_path.exists():
        return []
    entries = []
    for line in log_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return entries


def snapshot(log_path: Path) -> dict:
    """Everything the dashboard needs, in one JSON payload."""
    entries = read_entries(log_path)
    ok, reason = LogChain(log_path).verify()
    return {
        "chain": {"ok": ok, "reason": reason, "entries": len(entries)},
        "incidents": [incident.to_dict() for incident in build_incidents(entries)],
        "actions": [entry.get("event", {}) for entry in entries],
    }


class Handler(BaseHTTPRequestHandler):
    log_path: Path = Path("logs/blackbox.jsonl")

    def do_GET(self) -> None:  # noqa: N802 - stdlib naming
        route = urlparse(self.path).path
        if route == "/":
            self._send(200, INDEX.read_bytes(), "text/html; charset=utf-8")
        elif route == "/api/state":
            self._send(200, json.dumps(snapshot(self.log_path)).encode(), "application/json")
        else:
            self._send(404, b"not found", "text/plain")

    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args) -> None:  # noqa: A002 - silence request noise
        return


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="blackbox-dashboard", description="Live Agent Blackbox dashboard")
    parser.add_argument("--log", default="logs/blackbox.jsonl", help="path to the hash-chained event log")
    parser.add_argument("--port", type=int, default=8787)
    args = parser.parse_args(argv)

    Handler.log_path = Path(args.log)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"Agent Blackbox dashboard on http://127.0.0.1:{args.port}  (log: {args.log})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
