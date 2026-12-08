import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from averaging_down.data_adapters import clean_ohlcv


class TestCleanOhlcv(unittest.TestCase):
    def test_drops_zero_volume_and_invalid_closes_and_records_why(self):
        records = [
            {"date": "2024-01-01", "open": 10, "high": 11, "low": 9, "close": 10.5, "volume": 1000},
            {"date": "2024-01-02", "open": 10.5, "high": 10.5, "low": 10.5, "close": 10.5, "volume": 0},
            {"date": "2024-01-03", "open": 10, "high": 11, "low": 9, "close": math.nan, "volume": 500},
            {"date": "2024-01-04", "open": 10, "high": 12, "low": 9, "close": 11.0, "volume": None},
        ]
        rows, dropped = clean_ohlcv(records)
        self.assertEqual(rows, [{"date": "2024-01-01", "close": 10.5}, {"date": "2024-01-04", "close": 11.0}])
        self.assertEqual(
            dropped,
            [
                {"date": "2024-01-02", "reason": "zero_volume"},
                {"date": "2024-01-03", "reason": "invalid_close"},
            ],
        )


if __name__ == "__main__":
    unittest.main()
