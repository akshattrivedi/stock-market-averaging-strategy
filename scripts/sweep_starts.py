#!/usr/bin/env python3
"""Stress-test start dates: rerun the strategy from the first trading day of every month.

Example:
    uv run python scripts/sweep_starts.py --csv data/nse/SILVERBEES.csv \\
        --config config/india_example.json --output results/silverbees_sweep
    # Same, with harsher frictions:
    uv run python scripts/sweep_starts.py ... --set buy_fee_rate=0.003 --set slippage_rate=0.005
"""

import argparse
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from averaging_down.engine import Config, load_csv
from averaging_down.reporting import write_csv
from averaging_down.sweep import start_date_sweep


def build_config(raw: dict, overrides: list[str]) -> Config:
    """Accept a flat strategy config or a ``{strategy, portfolio}`` config, plus ``key=value`` overrides.

    With a portfolio block, the position cap matches a one-symbol portfolio run:
    ``min(strategy max_capital, total_capital_limit * max_position_weight)``.
    """
    strategy = dict(raw.get("strategy", raw))
    for item in overrides:
        key, _, value = item.partition("=")
        if key not in Config.__dataclass_fields__:
            raise SystemExit(f"Unknown config key in --set: {key}")
        strategy[key] = int(value) if key in ("initial_quantity", "max_additional_buys") else float(value)
    cfg = Config(**strategy)
    portfolio = raw.get("portfolio")
    if portfolio:
        cap = float(portfolio["total_capital_limit"]) * float(portfolio.get("max_position_weight", 1.0))
        cfg.max_capital = min(cfg.max_capital, cap)
    return cfg


def summarize(results: list[dict], cfg: Config) -> dict:
    exited = [r for r in results if r["status"] == "exited"]
    still_open = [r for r in results if r["status"] == "open"]
    return {
        "starts": len(results),
        "exited": len(exited),
        "open": len(still_open),
        "initial_blocked": sum(1 for r in results if r["status"] == "initial_blocked"),
        "median_days_to_exit": statistics.median(r["days_held"] for r in exited) if exited else None,
        "max_days_held": max((r["days_held"] for r in results), default=None),
        "peak_capital_committed": max((r["capital_committed"] for r in results), default=0.0),
        "worst_open_unrealized_return": min((r["unrealized_return"] for r in still_open), default=None),
        "starts_with_blocked_orders": sum(1 for r in results if r["blocked_orders"]),
        "config": cfg.__dict__,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--csv", required=True, help="date,close CSV for one symbol")
    p.add_argument("--config", required=True, help="strategy or {strategy, portfolio} JSON")
    p.add_argument(
        "--set",
        action="append",
        default=[],
        metavar="KEY=VALUE",
        help="override a strategy setting; repeatable",
    )
    p.add_argument("--output", default="results/sweep")
    a = p.parse_args()

    with open(a.config, encoding="utf-8") as f:
        cfg = build_config(json.load(f), a.set)
    results = start_date_sweep(load_csv(a.csv), cfg)
    summary = summarize(results, cfg)

    os.makedirs(a.output, exist_ok=True)
    write_csv(os.path.join(a.output, "sweep.csv"), results)
    with open(os.path.join(a.output, "sweep_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
