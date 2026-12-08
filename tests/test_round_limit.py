import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from averaging_down.engine import Config, run_backtest


class TestRoundLimit(unittest.TestCase):
    def test_trigger_after_last_allowed_round_is_logged_once(self):
        # 100 -> 80 uses the only allowed add; 60 and 55 are below the next trigger (64).
        rows = [{"date": str(i), "close": p} for i, p in enumerate([100, 80, 60, 55])]
        summary, events, _ = run_backtest(
            rows, Config(initial_quantity=100, max_additional_buys=1, max_capital=100000)
        )
        self.assertEqual([e["event"] for e in events], ["initial_buy", "average_buy", "blocked_max_rounds"])
        blocked = events[-1]
        self.assertEqual(blocked["date"], "2")
        self.assertEqual(blocked["quantity"], 200)
        self.assertEqual(summary["shares_open"], 200)


if __name__ == "__main__":
    unittest.main()
