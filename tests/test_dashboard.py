import json
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from tempfile import TemporaryDirectory

from blackbox import dashboard
from blackbox.logchain import LogChain


def sample_event(step, verdict, severity, reasons=None):
    return {
        "action": {"step_id": step, "tool": "read_file", "target": f"file{step}", "timestamp": "t"},
        "decision": {"verdict": verdict, "severity": severity, "reasons": reasons or []},
        "judgement": None,
    }


class DashboardTests(unittest.TestCase):
    def test_snapshot_with_entries(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "log.jsonl"
            chain = LogChain(path)
            chain.append(sample_event(1, "allow", "none"))
            chain.append(sample_event(2, "block", "high", ["credential/sensitive path touched"]))
            snap = dashboard.snapshot(path)
            self.assertTrue(snap["chain"]["ok"])
            self.assertEqual(snap["chain"]["entries"], 2)
            self.assertEqual(len(snap["incidents"]), 1)
            self.assertEqual(snap["incidents"][0]["severity"], "high")

    def test_missing_log_is_empty(self):
        with TemporaryDirectory() as tmp:
            snap = dashboard.snapshot(Path(tmp) / "nope.jsonl")
            self.assertEqual(snap["chain"]["entries"], 0)
            self.assertTrue(snap["chain"]["ok"])
            self.assertEqual(snap["incidents"], [])

    def test_http_api_serves_state(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "log.jsonl"
            LogChain(path).append(sample_event(1, "allow", "none"))
            dashboard.Handler.log_path = path
            server = dashboard.ThreadingHTTPServer(("127.0.0.1", 0), dashboard.Handler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                port = server.server_address[1]
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/state", timeout=5) as response:
                    data = json.load(response)
                self.assertEqual(data["chain"]["entries"], 1)
            finally:
                server.shutdown()
                server.server_close()

    def test_cross_origin_post_rejected_and_allowed_origin_echoed(self):
        with TemporaryDirectory() as tmp:
            dashboard.Handler.log_path = Path(tmp) / "log.jsonl"
            server = dashboard.ThreadingHTTPServer(("127.0.0.1", 0), dashboard.Handler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                port = server.server_address[1]
                body = json.dumps({"log": "log.jsonl"}).encode()
                allowed = urllib.request.Request(
                    f"http://127.0.0.1:{port}/api/verify", data=body,
                    headers={"Origin": "http://127.0.0.1:5173", "Content-Type": "application/json"},
                )
                with urllib.request.urlopen(allowed, timeout=5) as response:
                    self.assertEqual(response.status, 200)
                    self.assertEqual(response.headers.get("Access-Control-Allow-Origin"), "http://127.0.0.1:5173")
                evil = urllib.request.Request(
                    f"http://127.0.0.1:{port}/api/verify", data=body,
                    headers={"Origin": "https://evil.example", "Content-Type": "application/json"},
                )
                with self.assertRaises(urllib.error.HTTPError) as ctx:
                    urllib.request.urlopen(evil, timeout=5)
                self.assertEqual(ctx.exception.code, 403)
            finally:
                server.shutdown()
                server.server_close()

    def test_integrate_snippet_uses_real_module_and_upstream(self):
        with TemporaryDirectory() as tmp:
            dashboard.Handler.log_path = Path(tmp) / "log.jsonl"
            server = dashboard.ThreadingHTTPServer(("127.0.0.1", 0), dashboard.Handler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                port = server.server_address[1]
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/integrate", timeout=5) as response:
                    data = json.load(response)
                self.assertIn("python -m blackbox.cli", data["command"])
                self.assertIn("python demo/tools_server.py", data["command"])
                self.assertNotIn("python -m blackbox --upstream", data["command"])
            finally:
                server.shutdown()
                server.server_close()


if __name__ == "__main__":
    unittest.main()
