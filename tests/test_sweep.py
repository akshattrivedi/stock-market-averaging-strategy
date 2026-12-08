import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from averaging_down.engine import Config
from averaging_down.sweep import start_date_sweep

ROWS = [
    {"date": "2024-01-02", "close": 100.0},
    {"date": "2024-01-03", "close": 111.0},
    {"date": "2024-02-01", "close": 100.0},
    {"date": "2024-02-02", "close": 80.0},
    {"date": "2024-03-01", "close": 70.0},
]


class TestStartDateSweep(unittest.TestCase):
    def test_one_independent_backtest_per_month(self):
        results = start_date_sweep(ROWS, Config(initial_quantity=10, max_capital=100000))
        got = [
            (
                r["start_date"],
                r["status"],
                r["additional_buys"],
                r["capital_committed"],
                r["unrealized_pnl"],
                r["days_held"],
            )
            for r in results
        ]
        # Jan: 10@100 -> exit at 111 (+11%) next day. Feb: 10@100 + 10@80 = 1800, marked at 70 -> -400.
        # Mar: 10@70, still open, no P&L.
        self.assertEqual(
            got,
            [
                ("2024-01-02", "exited", 0, 1000.0, 0.0, 1),
                ("2024-02-01", "open", 1, 1800.0, -400.0, 29),
                ("2024-03-01", "open", 0, 700.0, 0.0, 0),
            ],
        )
        self.assertAlmostEqual(results[0]["realized_return"], 0.11, places=6)
        self.assertAlmostEqual(results[1]["buy_hold_return"], -0.30, places=6)


if __name__ == "__main__":
    unittest.main()
