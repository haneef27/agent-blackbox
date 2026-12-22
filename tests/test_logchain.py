import json
import tempfile
import unittest
from pathlib import Path

from blackbox.logchain import LogChain


class LogChainTests(unittest.TestCase):
    def test_append_and_verify(self):
        with tempfile.TemporaryDirectory() as tmp:
            chain = LogChain(Path(tmp) / "log.jsonl")
            chain.append({"msg": "one"})
            chain.append({"msg": "two"})
            ok, reason = chain.verify()
            self.assertTrue(ok, reason)

    def test_tamper_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "log.jsonl"
            chain = LogChain(path)
            chain.append({"msg": "one"})
            chain.append({"msg": "two"})
            lines = path.read_text(encoding="utf-8").splitlines()
            first = json.loads(lines[0])
            first["event"]["msg"] = "tampered"
            lines[0] = json.dumps(first, sort_keys=True)
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            ok, _ = chain.verify()
            self.assertFalse(ok)

    def test_corrupt_line_fails_verification_instead_of_crashing(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "log.jsonl"
            chain = LogChain(path)
            chain.append({"msg": "one"})
            with path.open("a", encoding="utf-8") as fh:
                fh.write("this is not json\n")
            ok, reason = chain.verify()
            self.assertFalse(ok)
            self.assertIn("unparseable", reason)


if __name__ == "__main__":
    unittest.main()
