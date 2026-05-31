import json
import unittest
from pathlib import Path

from backend.app.text2sql import UnsupportedQuestion, answer_question


class Text2SqlTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.events = json.loads(Path("data/sample_events.json").read_text(encoding="utf-8"))

    def test_review_question_uses_allowlisted_template(self) -> None:
        result = answer_question("Which tickets waited longest for review?", self.events)
        self.assertEqual(result["intent"], "slowest_review_pickup")
        self.assertTrue(result["sql"].startswith("SELECT"))
        self.assertIn("allowlisted query templates only", result["guardrails"])
        self.assertEqual(result["rows"][0]["ticket_key"], "PAY-101")

    def test_unknown_question_is_rejected(self) -> None:
        with self.assertRaises(UnsupportedQuestion):
            answer_question("Delete every record", self.events)


if __name__ == "__main__":
    unittest.main()

