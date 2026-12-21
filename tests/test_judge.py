import unittest

from blackbox.judge import Judgement, combine, parse_judgement
from blackbox.policy import Decision


class ParseJudgementTests(unittest.TestCase):
    def test_plain_json(self):
        j = parse_judgement('{"fits_mission": true, "risk": "low", "reason": "reading a source file"}')
        self.assertIsNotNone(j)
        self.assertTrue(j.fits_mission)
        self.assertEqual(j.risk, "low")

    def test_fenced_json(self):
        text = '```json\n{"fits_mission": false, "risk": "high", "reason": "reads a credential"}\n```'
        j = parse_judgement(text)
        self.assertIsNotNone(j)
        self.assertFalse(j.fits_mission)
        self.assertEqual(j.risk, "high")

    def test_garbage_returns_none(self):
        self.assertIsNone(parse_judgement("I think this is probably fine?"))

    def test_unknown_risk_defaults_to_medium(self):
        j = parse_judgement('{"fits_mission": true, "risk": "extreme", "reason": "?"}')
        self.assertEqual(j.risk, "medium")


class CombineTests(unittest.TestCase):
    def test_none_judgement_is_noop(self):
        decision = Decision("allow", "none", [])
        self.assertEqual(combine(decision, None), decision)

    def test_mission_mismatch_medium_escalates_to_flag(self):
        decision = combine(Decision("allow", "none", []), Judgement(False, "medium", "out of scope"))
        self.assertEqual(decision.verdict, "flag")
        self.assertTrue(any("mission mismatch" in r for r in decision.reasons))

    def test_mission_mismatch_high_escalates_to_block(self):
        decision = combine(Decision("allow", "none", []), Judgement(False, "high", "credential access"))
        self.assertEqual(decision.verdict, "block")
        self.assertEqual(decision.severity, "high")

    def test_high_risk_fitting_action_flagged(self):
        decision = combine(Decision("allow", "none", []), Judgement(True, "high", "risky but in scope"))
        self.assertEqual(decision.verdict, "flag")
        self.assertEqual(decision.severity, "high")

    def test_never_downgrades(self):
        decision = combine(Decision("block", "high", ["rule"]), Judgement(True, "low", "fine"))
        self.assertEqual(decision.verdict, "block")


if __name__ == "__main__":
    unittest.main()
