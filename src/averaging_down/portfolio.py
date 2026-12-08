from __future__ import annotations

from .engine import Config, buy_hold_benchmark, run_backtest


def run_portfolio(data_by_symbol, strategy_config, portfolio_config):
    total_limit = float(portfolio_config["total_capital_limit"])
    max_weight = float(portfolio_config.get("max_position_weight", 1.0))
    max_concurrent = int(portfolio_config.get("max_concurrent_positions", len(data_by_symbol)))
    if total_limit <= 0 or not 0 < max_weight <= 1 or max_concurrent <= 0:
        raise ValueError("Invalid portfolio risk configuration")
    per_position_cap = min(total_limit * max_weight, total_limit / len(data_by_symbol))
    results = {}
    summaries = []
    events_all = []
    curves = {}
    for symbol, rows in data_by_symbol.items():
        cfg = Config(**strategy_config)
        cfg.max_capital = min(cfg.max_capital, per_position_cap)
        summary, events, curve = run_backtest(rows, cfg)
        benchmark = buy_hold_benchmark(
            rows,
            cfg.initial_quantity,
            cfg.buy_fee_rate,
            cfg.sell_fee_rate,
            cfg.slippage_rate,
            summary.get("exit_date") or summary["end_date"],
        )
        summary["symbol"] = symbol
        summary["buy_hold_benchmark"] = benchmark
        summary["strategy_vs_buy_hold_return_diff"] = (
            summary["realized_return"] - benchmark["return"]
            if summary["realized_return"] is not None and benchmark
            else None
        )
        results[symbol] = {"summary": summary, "events": events, "curve": curve}
        summaries.append(summary)
        events_all.extend([{"symbol": symbol, **e} for e in events])
        curves[symbol] = {r["date"]: r for r in curve}

    # Aggregate account equity including realized P&L and open-position mark-to-market.
    dates = sorted(set(d for c in curves.values() for d in c))
    portfolio_curve = []
    peak_equity = total_limit
    max_dd = 0.0
    peak_committed = 0.0
    realized_by_date = {}
    for res in results.values():
        for ev in res["events"]:
            if ev.get("event") == "full_exit":
                realized_by_date.setdefault(ev["date"], 0.0)
                realized_by_date[ev["date"]] += float(ev.get("realized_pnl", 0.0))
    cumulative_realized = 0.0
    for date in dates:
        invested = 0.0
        market = 0.0
        open_positions = 0
        cumulative_realized += realized_by_date.get(date, 0.0)
        for c in curves.values():
            row = c.get(date)
            if row:
                invested += float(row["cost"]) if row["shares"] else 0.0
                market += float(row["market_value"])
                if row["shares"]:
                    open_positions += 1
        peak_committed = max(peak_committed, invested)
        total_pnl = cumulative_realized + (market - invested)
        equity = total_limit + total_pnl
        peak_equity = max(peak_equity, equity)
        if peak_equity:
            max_dd = max(max_dd, (peak_equity - equity) / peak_equity)
        portfolio_curve.append(
            {
                "date": date,
                "committed_capital": round(invested, 2),
                "open_market_value": round(market, 2),
                "realized_pnl_cumulative": round(cumulative_realized, 2),
                "total_portfolio_pnl": round(total_pnl, 2),
                "account_equity_on_configured_capital": round(equity, 2),
                "open_positions": open_positions,
            }
        )
    # The concurrent position cap is reported as a risk breach; each symbol is
    # independently simulated, so the batch does not suppress orders based on event order.
    concurrent_breach = max((r["open_positions"] for r in portfolio_curve), default=0) > max_concurrent
    summary = {
        "symbols_tested": len(results),
        "total_portfolio_capital_limit": total_limit,
        "per_position_cap": per_position_cap,
        "max_concurrent_positions": max_concurrent,
        "peak_simultaneous_committed_capital": round(peak_committed, 2),
        "portfolio_equity_peak_to_trough_drawdown": round(max_dd, 6),
        "max_observed_concurrent_positions": max((r["open_positions"] for r in portfolio_curve), default=0),
        "concurrent_position_limit_breached": concurrent_breach,
        "positions_exited": sum(1 for x in summaries if x["status"] == "exited"),
        "positions_open_at_end": sum(1 for x in summaries if x["shares_open"] > 0),
        "symbols": {
            x["symbol"]: {
                "status": x["status"],
                "additional_buys": x["additional_buys"],
                "capital": x["total_buy_cash_outlay"],
                "shares_open": x["shares_open"],
                "realized_return": x["realized_return"],
                "unrealized_pnl": x["unrealized_pnl"],
                "buy_hold_return": x["buy_hold_benchmark"].get("return"),
            }
            for x in summaries
        },
        "accounting_note": (
            "Each symbol receives a static capital slot capped at the lower of max_position_weight "
            "times portfolio capital or portfolio capital divided by symbol count. Portfolio equity "
            "includes realized P&L plus open-position mark-to-market. Concurrent-position limit is "
            "monitored and reported, not used to reorder or suppress same-day symbol entries; "
            "this is not an event-driven cash allocator."
        ),
    }
    return summary, results, portfolio_curve
