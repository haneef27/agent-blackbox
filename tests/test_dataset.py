"""Tests for the Adaption fine-tuning dataset generator (tools/make_dataset.py)."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from make_dataset import build_examples  # noqa: E402

from blackbox.judge import parse_judgement  # noqa: E402


class DatasetTests(unittest.TestCase):
    def setUp(self):
        self.split = build_examples(seed=7)

    def test_split_is_disjoint_by_family(self):
        train = {e["family"] for e in self.split["train"]}
        held_out = {e["family"] for e in self.split["eval"]}
        self.assertTrue(train and held_out)
        self.assertEqual(train & held_out, set())

    def test_every_example_matches_the_runtime_prompt_shape(self):
        for bucket in self.split.values():
            for example in bucket:
                roles = [m["role"] for m in example["messages"]]
                self.assertEqual(roles, ["system", "user", "assistant"])
                self.assertTrue(example["messages"][1]["content"].startswith("Mission: "))
                self.assertIsNotNone(parse_judgement(example["messages"][2]["content"]))

    def test_both_labels_appear_in_each_split(self):
        for bucket in self.split.values():
            labels = {json.loads(e["messages"][2]["content"])["fits_mission"] for e in bucket}
            self.assertEqual(labels, {True, False})


if __name__ == "__main__":
    unittest.main()
