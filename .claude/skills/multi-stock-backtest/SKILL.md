---
name: multi-stock-backtest
description: Run and interpret multi-symbol backtests of the averaging-down strategy across NSE instruments, including buy-and-hold comparisons and portfolio aggregation.
---

# Multi-Stock Backtesting

## Required setup
- List of NSE symbols and date range.
- Price data source and adjustment convention.
- Strategy parameters and portfolio limits.
- Initial quantity per symbol or a documented allocation method.

## Run
Use `scripts/backtest_portfolio.py --data-dir <dir> --symbols SYMBOL1,SYMBOL2 --config config/india_example.json --output results`.

## Interpretation
For each symbol, inspect:
- averaging rounds and total cash committed
- strategy return and buy-and-hold return
- whether the target exit occurred
- holding period, max drawdown and open exposure
- capital-limit or concurrent-position rejections

At portfolio level inspect:
- simultaneous committed capital
- remaining capacity and concentration
- aggregate daily mark-to-market value
- realized and unrealized P&L
- how many positions remain unresolved at the end

Do not report only winners. Include open/unresolved positions and symbols with no exit. Avoid survivorship bias: include delisted/failed securities where data is available and test many start dates.

A multi-symbol batch with independent initial entries is not a fully event-driven cash allocator. Clearly explain the repository's allocation convention and do not claim fills are guaranteed.
