---
name: averaging-down-strategy
description: Use when asked to explain, calculate, simulate or judge the averaging-down strategy (buy more after each 20% fall, doubling quantities, sell everything at +10%) for any stock or ETF, including "run it for <SYMBOL>" requests.
---

# Averaging-Down Strategy Analyst

Use this skill when the user asks to explain, calculate, simulate or assess the strategy.

## Default strategy semantics

- Initial order quantity is user-specified (example 100 shares).
- First additional order equals the initial quantity.
- Every later additional order doubles the previous additional order: 100 initial, then 100, 200, 400, 800...
- A trigger occurs after a 20% fall from the previous purchase reference/fill, not from the original entry.
- Exit the entire position once net sell proceeds reach 110% of cumulative buy cash outlay, unless user sets another target.
- Quantities are whole shares.
- Never assume unlimited averaging. Require maximum rounds and a hard capital limit.

## Formulas (no costs)

For initial price P0, initial quantity Q0, decline d, and n additional buys:
- Trigger level k: `Pk = P0 * (1-d)^k`
- Initial quantity: `q0 = Q0`
- Additional quantity k>=1: `qk = Q0 * 2^(k-1)`
- Total shares: `S = Q0 * 2^n`
- Total cost: `C = sum(qk * Pk)`
- Average cost: `C/S`
- Exit price: `C*(1+target_return)/S`

With fees/slippage, solve target price from net sell proceeds after costs.

## Mandatory analysis workflow

1. Establish ticker, exchange, period, initial quantity and data source. Ask one concise question if essential information is missing.
2. Do not invent price history. Prefer user-provided CSV or the repository's NSE data adapter. State provider and retrieval time.
3. Validate dates, duplicates, missing observations, corporate-action treatment and positive prices.
4. State daily-close fill assumptions, fees, slippage, max rounds, per-position cap and total portfolio cap.
5. Report completed averaging rounds, capital committed, shares, average cost, exit status, return, max drawdown, time in position and blocked orders.
6. Compare with buy-and-hold using same start date, initial quantity and comparable exit/end date.
7. For multi-stock tests, report individual results and aggregate portfolio exposure; do not rank stocks solely by profit without drawdown and capital context.
8. Stress-test multiple start dates, higher friction, max-round limits and adverse securities. A single backtest is one buy-sell cycle from the first date only, so always run `scripts/sweep_starts.py` too, once with the base config and again with `--set` overrides (for example `--set buy_fee_rate=0.003 --set slippage_rate=0.005`, `--set target_return=0.05`, `--set max_additional_buys=2`).
9. Clearly distinguish hypothetical scenario arithmetic from historical backtest results.

## Risk and instrument checks

- A 20% fall is not proof of undervaluation.
- The next buy costs 1.6x the prior additional buy under 20% sequential falls because quantity doubles while price falls to 80%.
- A security may keep falling, become illiquid, be suspended or never recover.
- For Indian securities, account for brokerage, STT, exchange charges, GST, stamp duty, SEBI fees, DP charges, taxes, spreads, circuit limits and corporate actions.
- For ETFs, use ETF-specific analysis (tracking difference/error, expense ratio, NAV/iNAV, liquidity, spread and underlying exposure), not operating-company P/E/earnings analysis.

## Safety of conclusions

Never promise a 10% profit, describe this as safe, or imply backtests predict future returns. Explain survivorship bias and execution limitations. For investment decisions, state: "I'm not a financial advisor."

## Repository

Run everything through uv (see `CLAUDE.md`):
- `uv run python scripts/fetch_nse_data.py` for Yahoo Finance `.NS` downloads (needs `uv sync --extra india`).
- `uv run python scripts/backtest_portfolio.py` for portfolio tests (one or many symbols).
- `uv run python scripts/backtest.py` for a single CSV with a flat strategy config.
- `uv run python scripts/sweep_starts.py` for the start-date stress test.
- `make test` for tests.
