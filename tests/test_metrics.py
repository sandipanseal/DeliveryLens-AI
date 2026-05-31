import json
import unittest
from pathlib import Path

from backend.app.metrics import metric_summary, roi_summary, ticket_rows


class MetricsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.events = json.loads(Path("data/sample_events.json").read_text(encoding="utf-8"))

    def test_ticket_rows_aggregate_linkage_and_failures(self) -> None:
        rows = {row["ticket_key"]: row for row in ticket_rows(self.events)}
        self.assertEqual(rows["PAY-101"]["pipeline_failures"], 2)
        self.assertEqual(rows["PAY-102"]["blocked_hours"], 28.0)
        self.assertFalse(rows["WEB-212"]["linked_merge_request"])

    def test_summary_is_derived_from_events(self) -> None:
        summary = metric_summary(self.events)
        self.assertEqual(summary["ticket_count"], 8)
        self.assertEqual(summary["deployed_ticket_count"], 8)
        self.assertGreater(summary["blocked_hours"], 0)
        self.assertGreater(summary["pipeline_failure_rate"], 0)

    def test_roi_uses_explicit_assumption(self) -> None:
        roi = roi_summary(self.events, hourly_cost=100)
        self.assertEqual(roi["assumptions"]["hourly_engineering_cost_usd"], 100)
        self.assertGreater(roi["estimated_engineering_hours_saved"], 0)
        self.assertEqual(
            roi["estimated_savings_usd"], roi["estimated_engineering_hours_saved"] * 100
        )


if __name__ == "__main__":
    unittest.main()

