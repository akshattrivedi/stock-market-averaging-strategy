#!/usr/bin/env python3
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from averaging_down.engine import Config, buy_hold_benchmark, load_csv, run_backtest
from averaging_down.reporting import write_csv as write


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--csv", required=True)
    p.add_argument("--config", required=True)
    p.add_argument("--output", default="results")
    a = p.parse_args()
    with open(a.config) as f:
        cfg = Config(**json.load(f))
    rows = load_csv(a.csv)
    s, e, c = run_backtest(rows, cfg)
    s["buy_hold_benchmark"] = buy_hold_benchmark(
        rows,
        cfg.initial_quantity,
        cfg.buy_fee_rate,
        cfg.sell_fee_rate,
        cfg.slippage_rate,
        s["exit_date"] or s["end_date"],
    )
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "summary.json"), "w") as f:
        json.dump(s, f, indent=2)
    write(os.path.join(a.output, "trades.csv"), e)
    write(os.path.join(a.output, "equity_curve.csv"), c)
    print(json.dumps(s, indent=2))


if __name__ == "__main__":
    main()
