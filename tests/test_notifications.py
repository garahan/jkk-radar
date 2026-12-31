import json
import tempfile
import unittest
from pathlib import Path

from scraper.notifications import (
    load_daily_alert_state,
    record_sent_alerts,
    select_daily_alerts,
)


class DailyAlertTests(unittest.TestCase):
    def test_daily_state_resets_on_new_day(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "daily.json"
            path.write_text(
                json.dumps({"date": "2026-07-25", "sent_count": 3}),
                encoding="utf-8",
            )

            self.assertEqual(
                load_daily_alert_state(path, today="2026-07-26"),
                {"date": "2026-07-26", "sent_count": 0},
            )

    def test_selects_only_remaining_best_unique_buildings(self):
        apartments = [
            {"uid": "a1", "name": "A", "match_score": 4.0, "distance_km": 4, "price": 60_000},
            {"uid": "a2", "name": "A", "match_score": 5.0, "distance_km": 3, "price": 65_000},
            {"uid": "b1", "name": "B", "match_score": 4.5, "distance_km": 5, "price": 55_000},
            {"uid": "c1", "name": "C", "match_score": 3.0, "distance_km": 2, "price": 50_000},
        ]

        selected = select_daily_alerts(apartments, sent_count=1)

        self.assertEqual([item["uid"] for item in selected], ["a2", "b1"])

    def test_returns_nothing_after_daily_limit(self):
        self.assertEqual(
            select_daily_alerts(
                [{"uid": "a", "name": "A", "match_score": 5}],
                sent_count=3,
            ),
            [],
        )

    def test_sent_count_never_exceeds_three(self):
        state = record_sent_alerts(
            {"date": "2026-07-26", "sent_count": 2},
            sent_count=4,
        )
        self.assertEqual(state["sent_count"], 3)


if __name__ == "__main__":
    unittest.main()
