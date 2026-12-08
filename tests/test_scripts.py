import csv
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")


class TestBacktestScript(unittest.TestCase):
    def test_single_backtest_writes_trade_log_including_exit(self):
        # AAA sample: buys 100@100, 100@80, 200@64, 400@51.2 (cost 51,280), sells 800@71.
        with tempfile.TemporaryDirectory() as tmp:
            cfg = os.path.join(tmp, "cfg.json")
            with open(cfg, "w") as f:
                json.dump({"initial_quantity": 100, "max_additional_buys": 3, "max_capital": 100000}, f)
            out = os.path.join(tmp, "out")
            proc = subprocess.run(
                [
                    sys.executable,
                    os.path.join(ROOT, "scripts", "backtest.py"),
                    "--csv",
                    os.path.join(ROOT, "data", "sample_prices", "AAA.csv"),
                    "--config",
                    cfg,
                    "--output",
                    out,
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            with open(os.path.join(out, "trades.csv"), newline="") as f:
                trades = list(csv.DictReader(f))
            self.assertEqual(
                [t["event"] for t in trades],
                ["initial_buy", "average_buy", "average_buy", "average_buy", "full_exit"],
            )
            self.assertAlmostEqual(float(trades[-1]["realized_pnl"]), 5520.0, places=2)


class TestSweepScript(unittest.TestCase):
    def test_sweep_writes_one_row_per_month_and_applies_overrides(self):
        prices = [
            ("2024-01-02", 100),
            ("2024-01-03", 111),
            ("2024-02-01", 100),
            ("2024-02-02", 80),
            ("2024-03-01", 70),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "X.csv")
            with open(data, "w") as f:
                f.write("date,close\n" + "".join(f"{d},{p}\n" for d, p in prices))
            cfg = os.path.join(tmp, "cfg.json")
            with open(cfg, "w") as f:
                json.dump(
                    {
                        "strategy": {"initial_quantity": 10, "max_additional_buys": 5},
                        "portfolio": {"total_capital_limit": 100000, "max_position_weight": 0.2},
                    },
                    f,
                )
            out = os.path.join(tmp, "out")
            proc = subprocess.run(
                [
                    sys.executable,
                    os.path.join(ROOT, "scripts", "sweep_starts.py"),
                    "--csv",
                    data,
                    "--config",
                    cfg,
                    "--set",
                    "max_additional_buys=0",
                    "--output",
                    out,
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            with open(os.path.join(out, "sweep.csv"), newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual([r["start_date"] for r in rows], ["2024-01-02", "2024-02-01", "2024-03-01"])
            # With no averaging allowed, the February start holds 10 units and logs the skipped buy.
            self.assertEqual((rows[1]["additional_buys"], rows[1]["blocked_orders"]), ("0", "1"))


if __name__ == "__main__":
    unittest.main()
