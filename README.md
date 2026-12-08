# NSE Averaging-Down Research & Backtesting Toolkit

A complete research repository for testing a rule-based averaging strategy across multiple Indian-listed instruments.

## Strategy

- Buy an initial quantity `Q0`.
- After each consecutive 20% decline from the previous purchase reference price, add shares.
- First additional buy = `Q0`; each subsequent additional buy doubles the previous additional buy: `Q0, Q0, 2Q0, 4Q0, 8Q0...` including the initial purchase in the sequence.
- Exit the entire position when net proceeds reach the configured profit target on cumulative buy cash outlay (default 10%).
- Never average indefinitely: enforce maximum averaging rounds, per-position capital, total portfolio capital and concurrent-position limits.

## Features

- **Indian-market data adapter:** Yahoo Finance download adapter for NSE symbols using `.NS` suffix through optional `yfinance`; CSV import for any verified data source; supports symbol mapping and explicit date ranges.
- **Multi-symbol batch backtest:** run the same strategy on a watchlist and compare each symbol.
- **Portfolio-level risk controls:** capital budget, per-position allocation cap, maximum concurrent holdings, max averaging rounds, and portfolio exposure reporting.
- **Buy-and-hold benchmark:** compares the strategy against holding the initial purchase quantity from the same first date through the same exit/end date.
- **Trading frictions:** configurable buy/sell fees and slippage as simplified percentage assumptions.
- **Reports:** per-symbol trades, daily equity curves, benchmark comparison, portfolio summary, rejected buys and risk-limit events.
- **Start-date stress test:** rerun the strategy from every month's first trading day, with optional overrides for costs, target, rounds and capital.
- **Data provenance:** downloads drop zero-volume placeholder rows and record provider, dates and every dropped row.
- **Claude Code ready:** `CLAUDE.md` plus four project skills (data preparation, strategy analysis, backtesting, risk review). See [docs/CLAUDE_SKILLS.md](docs/CLAUDE_SKILLS.md).

## Quick start

This project uses [uv](https://docs.astral.sh/uv/) to manage Python (3.13, pinned in `.python-version`) and dependencies (locked in `uv.lock`).

```bash
uv sync --extra india            # or: make install
uv run python -m unittest discover -s tests -v   # or: make test
make sample                      # backtest the bundled sample data
make check                       # lint + tests + sample must match examples/sample_results
```

`uv run` uses the project's `.venv`, so there is nothing to activate. The `india` extra adds yfinance and pandas, which are only needed to download data.

### 1. Download NSE data

```bash
uv run python scripts/fetch_nse_data.py \
  --symbols RELIANCE,TCS,INFY,HDFCBANK \
  --start 2020-01-01 --end 2025-12-31 \
  --output data/nse
```

The adapter queries Yahoo Finance symbols such as `RELIANCE.NS`. Yahoo Finance is a third-party data source, not NSE. Verify corporate-action adjustments, missing dates and prices independently. The `--end` date follows yfinance's exclusive-end convention.

### 2. Run a multi-stock portfolio backtest

```bash
uv run python scripts/backtest_portfolio.py \
  --data-dir data/nse \
  --symbols RELIANCE,TCS,INFY,HDFCBANK \
  --config config/india_example.json \
  --output results
```

### 3. Run a single CSV

```bash
uv run python scripts/backtest.py \
  --csv data/sample_prices/AAA.csv \
  --config config/example.json \
  --output results/single
```

### 4. Stress-test start dates

A backtest is one buy-sell cycle from the first date; the engine does not re-enter after selling. To see how the strategy fares across market conditions, rerun it from the first trading day of every month:

```bash
uv run python scripts/sweep_starts.py \
  --csv data/nse/SILVERBEES.csv \
  --config config/india_example.json \
  --output results/silverbees_sweep

# same, with harsher assumptions (repeat --set as needed)
uv run python scripts/sweep_starts.py --csv data/nse/SILVERBEES.csv --config config/india_example.json \
  --set buy_fee_rate=0.003 --set sell_fee_rate=0.003 --set slippage_rate=0.005 --output results/silverbees_costly
```

## Output files

- `portfolio_summary.json` — portfolio-level return, capital and risk summary
- `symbol_comparison.csv` — per-symbol strategy vs buy-and-hold results
- `portfolio_equity_curve.csv` — daily aggregate marked-to-market equity
- `trades_<SYMBOL>.csv` — all buys, exits and blocked orders
- `equity_<SYMBOL>.csv` — per-symbol daily position values
- `summary_<SYMBOL>.json` — per-symbol metrics
- `<SYMBOL>.provenance.json` — written next to each downloaded CSV: provider, dates, dropped rows
- `sweep.csv`, `sweep_summary.json` — one row per start month, and totals (from `sweep_starts.py`)

## Data format

Each symbol file must be named `<SYMBOL>.csv` and contain:

```csv
date,close
2024-01-02,100.0
2024-01-03,98.5
```

You can also use `--source csv` and bring your own adjusted price data. The CSV loader checks for required columns, duplicate dates, invalid and non-positive closes.

## Important backtest conventions

- Daily close-based signals and same-close modeled fills are a simplifying assumption. This does not establish intraday order of trigger/target hits.
- At most one averaging buy is processed per symbol per daily bar. A gap through multiple levels is not treated as multiple fills at one close.
- The exit condition is checked before an averaging buy on a given bar.
- Buy-and-hold buys the initial quantity at the first available close and holds to the strategy's exit date or the data end date.
- Portfolio cash accounting is simplified: each symbol receives a static capital slot capped at the lower of the configured position-weight limit or equal allocation across the selected symbols. This keeps the sum of maximum symbol slots within the portfolio capital limit. The concurrent-position cap is monitored and reported, not used for event-priority order suppression. The model does not allocate idle cash interest.
- Percentage costs are configurable estimates. This is not a full NSE fee/tax calculator.

## Indian-market limitations and checks

For NSE instruments, verify symbol, exchange, corporate actions, adjusted/unadjusted price treatment, liquidity, spreads, circuit limits, suspensions and delistings. Include brokerage, STT, exchange transaction charges, GST, stamp duty, SEBI charges, DP charges where relevant, and capital-gains taxes in a separate tax model. ETF analysis differs from company analysis: for gold ETFs examine tracking difference/error, expense ratio, iNAV/NAV, liquidity, spread, gold price and INR exposure—not P/E or earnings.

## Responsible use

This is an educational research tool, not investment advice or a trade execution system. It does not predict returns or guarantee that a stock will recover. Backtest results are sensitive to data quality, survivorship bias, start dates, market regime, and execution assumptions. Always test failed/delisted securities and out-of-sample periods. I'm not a financial advisor.

## Sample output

A sample portfolio run using synthetic (not real market) price data is included in `examples/sample_results/`. It demonstrates the report schema only; do not treat it as historical performance.
