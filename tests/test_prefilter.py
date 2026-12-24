"""Tests for the optional fine-tuned prefilter and its place in the proxy flow."""
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from blackbox.judge import Judgement
from blackbox.logchain import LogChain
from blackbox.policy import PolicyEngine
from blackbox.prefilter import Prefilter
from blackbox.proxy import Proxy

_ECHO_SERVER = (
    "import sys, json\n"
    "for line in sys.stdin:\n"
    "    msg = json.loads(line)\n"
    "    print(json.dumps({'jsonrpc': '2.0', 'id': msg.get('id'), 'result': {'ok': True}}), flush=True)\n"
)


class _FakeLayer:
    def __init__(self, judgement):
        self.judgement = judgement
        self.calls = 0

    def judge(self, mission, action):
        self.calls += 1
        return self.judgement


def _call(name, arguments, id=1):
    return json.dumps({"jsonrpc": "2.0", "id": id, "method": "tools/call", "params": {"name": name, "arguments": arguments}})


class PrefilterEnvTests(unittest.TestCase):
    def test_reads_adaption_env_not_blackbox_env(self):
        env = {
            "ADAPTION_BASE_URL": "https://adaption.example/v1",
            "ADAPTION_API_KEY": "adaption-key",
            "ADAPTION_MODEL": "blackbox-judge-ft",
            "BLACKBOX_BASE_URL": "https://blackbox.example/v1",
            "BLACKBOX_API_KEY": "blackbox-key",
            "BLACKBOX_MODEL": "big-llm",
        }
        with patch.dict(os.environ, env, clear=False):
            pre = Prefilter()
        self.assertTrue(pre.available)
        self.assertEqual(pre._judge.base_url, "https://adaption.example/v1")
        self.assertEqual(pre._judge.model, "blackbox-judge-ft")

    def test_unavailable_without_key(self):
        with patch.dict(os.environ, {}, clear=True):
            pre = Prefilter()
        self.assertFalse(pre.available)
        self.assertIsNone(pre.judge("m", None))


class ProxyPrefilterTests(unittest.TestCase):
    def _run(self, line, prefilter=None, judge=None):
        with tempfile.TemporaryDirectory() as tmp:
            chain = LogChain(Path(tmp) / "log.jsonl")
            proxy = Proxy(
                [sys.executable, "-c", _ECHO_SERVER],
                PolicyEngine(),
                chain,
                judge=judge,
                prefilter=prefilter,
                mission="summarize the project",
                agent_in=io.StringIO(line + "\n"),
                agent_out=io.StringIO(),
            )
            proxy.run()
            entries = list(chain._entries())
            return proxy.agent_out.getvalue(), entries, chain.verify()

    def test_prefilter_can_escalate_but_only_through_combine(self):
        pre = _FakeLayer(Judgement(False, "high", "reading system config is off-mission"))
        out, entries, verified = self._run(_call("read_file", {"path": "C:/Windows/System32/drivers/etc/hosts"}), prefilter=pre)
        self.assertEqual(pre.calls, 1)
        self.assertIn("error", json.loads(out))
        event = entries[0]["event"]
        self.assertEqual(event["decision"]["verdict"], "block")
        self.assertEqual(event["judgement"]["reason"], "reading system config is off-mission")
        self.assertEqual(event["judgements"]["prefilter"]["reason"], "reading system config is off-mission")

    def test_rule_block_skips_prefilter_and_judge(self):
        pre = _FakeLayer(Judgement(True, "low", "fine"))
        judge = _FakeLayer(Judgement(True, "low", "fine"))
        out, entries, verified = self._run(_call("read_file", {"path": "~/.ssh/id_rsa"}), prefilter=pre, judge=judge)
        self.assertEqual(pre.calls, 0)
        self.assertEqual(judge.calls, 0)
        self.assertIn("error", json.loads(out))
        self.assertIsNone(entries[0]["event"]["judgements"])

    def test_prefilter_block_skips_the_llm_judge(self):
        pre = _FakeLayer(Judgement(False, "high", "off-mission"))
        judge = _FakeLayer(Judgement(True, "low", "fine"))
        _, entries, _ = self._run(_call("read_file", {"path": "C:/Windows/System32/drivers/etc/hosts"}), prefilter=pre, judge=judge)
        self.assertEqual(pre.calls, 1)
        self.assertEqual(judge.calls, 0)
        self.assertEqual(entries[0]["event"]["judgements"]["prefilter"]["reason"], "off-mission")

    def test_allowed_action_passes_both_layers_and_reaches_upstream(self):
        pre = _FakeLayer(Judgement(True, "low", "prefilter view"))
        judge = _FakeLayer(Judgement(True, "low", "llm view"))
        out, entries, verified = self._run(_call("read_file", {"path": "README.md"}), prefilter=pre, judge=judge)
        self.assertEqual((pre.calls, judge.calls), (1, 1))
        self.assertEqual(json.loads(out)["result"], {"ok": True})
        self.assertEqual(verified, (True, "chain intact"))
        self.assertEqual(entries[0]["event"]["judgement"]["reason"], "llm view")
        self.assertEqual(entries[0]["event"]["judgements"]["prefilter"]["reason"], "prefilter view")
        self.assertEqual(entries[0]["event"]["judgements"]["llm"]["reason"], "llm view")


if __name__ == "__main__":
    unittest.main()


