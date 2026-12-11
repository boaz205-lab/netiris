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
