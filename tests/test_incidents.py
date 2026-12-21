import unittest

from blackbox.incidents import build_incidents, render_markdown


def entry(verdict, severity, reasons=None, step=1):
    return {
        "event": {
            "action": {"step_id": step, "tool": "read_file", "target": f"file{step}", "timestamp": "t"},
            "decision": {"verdict": verdict, "severity": severity, "reasons": reasons or []},
        }
    }


class IncidentTests(unittest.TestCase):
    def test_no_incidents_when_all_allowed(self):
        self.assertEqual(build_incidents([entry("allow", "none")]), [])

    def test_groups_nearby_flags(self):
        entries = [
            entry("allow", "none"),
            entry("flag", "medium", ["egress"]),
            entry("block", "high", ["credential"]),
            entry("allow", "none"),
            entry("allow", "none"),
            entry("allow", "none"),
            entry("flag", "low", ["later"]),
        ]
        incidents = build_incidents(entries)
        self.assertEqual(len(incidents), 2)
        self.assertEqual(incidents[0].severity, "high")
        self.assertIn("egress", incidents[0].reasons)
        self.assertIn("credential", incidents[0].reasons)

    def test_markdown_renders(self):
        incidents = build_incidents([entry("block", "high", ["credential read"])])
        text = render_markdown(incidents[0])
        self.assertIn("Incident 1", text)
        self.assertIn("HIGH", text)
        self.assertIn("credential read", text)


if __name__ == "__main__":
    unittest.main()
