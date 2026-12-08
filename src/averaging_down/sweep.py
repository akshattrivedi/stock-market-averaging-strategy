"""Start-date sweep: rerun the strategy from the first trading day of each month."""

from __future__ import annotations

import datetime as dt
from dataclasses import replace

from .engine import Config, buy_hold_benchmark, run_backtest


def start_date_sweep(rows: list[dict], config: Config) -> list[dict]:
    """Run one independent backtest per month, starting on that month's first row.

    Rows must be sorted by ISO date (``YYYY-MM-DD``), as ``load_csv`` returns them.
    """
    starts, seen = [], set()
    for i, row in enumerate(rows):
        month = str(row["date"])[:7]
        if month not in seen:
            seen.add(month)
            starts.append(i)

    last_date = dt.date.fromisoformat(str(rows[-1]["date"]))
    results = []
    for i in starts:
        cfg = replace(config)
        summary, events, _ = run_backtest(rows[i:], cfg)
        start = dt.date.fromisoformat(str(rows[i]["date"]))
        end = dt.date.fromisoformat(summary["exit_date"]) if summary["exit_date"] else last_date
        benchmark = buy_hold_benchmark(
            rows[i:],
            cfg.initial_quantity,
            cfg.buy_fee_rate,
            cfg.sell_fee_rate,
            cfg.slippage_rate,
            summary["exit_date"] or summary["end_date"],
        )
        is_open = summary["status"] == "open"
        cost = summary["total_buy_cash_outlay"]
        results.append(
            {
                "start_date": str(rows[i]["date"]),
                "start_price": float(rows[i]["close"]),
                "status": summary["status"],
                "additional_buys": summary["additional_buys"],
                "capital_committed": cost,
                "shares_open": summary["shares_open"],
                "average_cost": summary["average_cost"],
                "target_exit_market_price": summary["target_exit_market_price"],
                "days_held": (end - start).days,
                "realized_return": summary["realized_return"],
                "unrealized_pnl": summary["unrealized_pnl"],
                "unrealized_return": round(summary["unrealized_pnl"] / cost, 6) if is_open and cost else None,
                "buy_hold_return": benchmark.get("return"),
                "max_position_drawdown": summary["max_position_market_value_drawdown"],
                "blocked_orders": sum(1 for e in events if e["event"].startswith("blocked")),
            }
        )
    return results
