import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import analyse


class PublicDataTests(unittest.TestCase):
    def test_rolling_history_upserts_aggregate_keys_idempotently(self):
        today = pd.Timestamp.now(tz="UTC").normalize().tz_localize(None)
        history = pd.DataFrame([
            {
                "date": today - pd.Timedelta(days=1),
                "country": "KE",
                "continent": "Africa",
                "category": "phishing",
                "source": "test",
                "count": 2,
            },
            {
                "date": today - pd.Timedelta(days=1),
                "country": "KE",
                "continent": "Africa",
                "category": "phishing",
                "source": "test",
                "count": 3,
            },
            {
                "date": today - pd.Timedelta(days=2),
                "country": "US",
                "continent": "North America",
                "category": "phishing",
                "source": "test",
                "count": 8,
            },
        ])
        new_aggregates = pd.DataFrame([{
            "date": today - pd.Timedelta(days=1),
            "country": "KE",
            "continent": "Africa",
            "category": "phishing",
            "source": "test",
            "count": 4,
        }])

        with tempfile.TemporaryDirectory() as history_dir:
            history.to_csv(Path(history_dir) / "rolling_90_days.csv", index=False)
            with patch.object(analyse, "HISTORY_DATA_DIR", Path(history_dir)):
                first_update = analyse.update_rolling_history(new_aggregates)
                second_update = analyse.update_rolling_history(new_aggregates)

        self.assertEqual(len(second_update), 2)
        self.assertEqual(second_update["count"].sum(), 12)
        self.assertFalse(second_update.duplicated(
            ["date", "country", "continent", "category", "source"]
        ).any())
        self.assertEqual(first_update["count"].sum(), 12)

    def test_suppresses_exact_counts_below_public_threshold(self):
        history = pd.DataFrame([
            {
                "date": "2026-12-10",
                "country": "KE",
                "continent": "Africa",
                "category": "phishing",
                "source": "test",
                "count": 4,
            },
            {
                "date": "2026-12-10",
                "country": "US",
                "continent": "North America",
                "category": "phishing",
                "source": "test",
                "count": 5,
            },
        ])

        with tempfile.TemporaryDirectory() as output_dir:
            with patch.object(analyse, "PUBLIC_DATA_DIR", Path(output_dir)):
                analyse.generate_public_cube(history)
                cube_path = Path(output_dir) / "cube.json"
                public_rows = json.loads(cube_path.read_text(encoding="utf-8"))

        self.assertIsNone(public_rows[0]["count"])
        self.assertTrue(public_rows[0]["low_count"])
        self.assertEqual(public_rows[1]["count"], 5)
        self.assertFalse(public_rows[1]["low_count"])


if __name__ == "__main__":
    unittest.main()
