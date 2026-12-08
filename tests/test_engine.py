import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from averaging_down.data_adapters import normalize_nse_symbol
from averaging_down.engine import Config, buy_hold_benchmark, run_backtest
from averaging_down.portfolio import run_portfolio


class TestEngine(unittest.TestCase):
    def test_exact_quantity_sequence_and_exit_price(self):
        rows = [{"date": str(i), "close": p} for i, p in enumerate([100, 80, 64, 51.2])]
        s, e, c = run_backtest(rows, Config(initial_quantity=100, max_additional_buys=3, max_capital=100000))
        self.assertEqual(
            [x["quantity"] for x in e if x["event"] in ("initial_buy", "average_buy")], [100, 100, 200, 400]
        )
        self.assertEqual(s["shares_open"], 800)
        self.assertAlmostEqual(s["total_buy_cash_outlay"], 51280, 2)
        self.assertAlmostEqual(s["target_exit_market_price"], 70.51, 2)

    def test_exit_target(self):
        rows = [{"date": str(i), "close": p} for i, p in enumerate([100, 80, 64, 51.2, 71])]
        s, e, c = run_backtest(rows, Config(initial_quantity=100, max_additional_buys=3, max_capital=100000))
        self.assertEqual(s["status"], "exited")
        self.assertGreaterEqual(s["realized_return"], 0.10)

    def test_cap_blocks_order(self):
        rows = [{"date": "1", "close": 100}, {"date": "2", "close": 80}]
        s, e, c = run_backtest(rows, Config(initial_quantity=100, max_capital=15000))
        self.assertTrue(any(x["event"] == "blocked_position_cap" for x in e))

    def test_buy_hold_benchmark(self):
        rows = [{"date": "1", "close": 100}, {"date": "2", "close": 110}]
        b = buy_hold_benchmark(rows, 100)
        self.assertAlmostEqual(b["return"], 0.10, 6)

    def test_nse_symbol(self):
        self.assertEqual(normalize_nse_symbol("reliance"), "RELIANCE.NS")
        self.assertEqual(normalize_nse_symbol("GOLDBEES.NS"), "GOLDBEES.NS")

    def test_portfolio_outputs_comparison(self):
        data = {
            "AAA": [{"date": "1", "close": 100}, {"date": "2", "close": 80}],
            "BBB": [{"date": "1", "close": 50}, {"date": "2", "close": 55}],
        }
        strategy = {"initial_quantity": 10, "max_additional_buys": 1, "max_capital": 10000}
        portfolio = {"total_capital_limit": 50000, "max_position_weight": 0.5, "max_concurrent_positions": 2}
        s, r, c = run_portfolio(data, strategy, portfolio)
        self.assertEqual(s["symbols_tested"], 2)
        self.assertIn("buy_hold_benchmark", r["AAA"]["summary"])
        self.assertTrue(c)


if __name__ == "__main__":
    unittest.main()
