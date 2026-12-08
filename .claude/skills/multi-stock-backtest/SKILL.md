---
name: multi-stock-backtest
description: Use when running or interpreting backtests of the averaging-down strategy on one or more NSE symbols, including buy-and-hold comparisons, start-date sweeps and portfolio aggregation.
---

# Multi-Stock Backtesting

## Required setup
- List of NSE symbols and date range.
- Price data source and adjustment convention.
- Strategy parameters and portfolio limits.
- Initial quantity per symbol or a documented allocation method.

## Run
`uv run python scripts/backtest_portfolio.py --data-dir data/nse --symbols SYMBOL1,SYMBOL2 --config config/india_example.json --output results/<name>`

Then, for each symbol of interest:

`uv run python scripts/sweep_starts.py --csv data/nse/<SYMBOL>.csv --config config/india_example.json --output results/<symbol>_sweep`

The engine runs one buy-sell cycle per symbol and never re-enters after an exit, so a single run only describes the first start date. The sweep reruns it from the first trading day of every month and writes `sweep.csv` plus `sweep_summary.json`.

## Interpretation
For each symbol, inspect:
- averaging rounds and total cash committed
- strategy return and buy-and-hold return
- whether the target exit occurred
- holding period, max drawdown and open exposure
- blocked orders: `blocked_position_cap` (capital limit) and `blocked_max_rounds` (round limit reached while the next trigger was hit; logged once)

At portfolio level inspect:
- simultaneous committed capital
- remaining capacity and concentration
- aggregate daily mark-to-market value
- realized and unrealized P&L
- how many positions remain unresolved at the end

Do not report only winners. Include open/unresolved positions and symbols with no exit. Avoid survivorship bias: include delisted/failed securities where data is available and test many start dates.

A multi-symbol batch with independent initial entries is not a fully event-driven cash allocator. Clearly explain the repository's allocation convention and do not claim fills are guaranteed.
