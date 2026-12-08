# CLAUDE.md

Research toolkit that backtests one averaging-down strategy on NSE stocks and ETFs: buy `Q0`, buy more after each 20% fall from the last buy (`Q0, Q0, 2Q0, 4Q0…`), sell everything at +10% net of costs, within round and capital limits. Educational only: it is not a trading system and its results are not investment advice.

## Commands

Always use uv. Never `pip install` or `python -m venv`.

```bash
make install        # uv sync --extra india (adds yfinance + pandas for downloads)
make test           # unit tests
make lint           # ruff check + format check
make format         # ruff format + autofix
make check          # lint + test + sample backtest must match examples/sample_results exactly
uv run python scripts/fetch_nse_data.py --symbols SILVERBEES --start 2022-01-01 --end 2026-12-10 --output data/nse
uv run python scripts/backtest_portfolio.py --data-dir data/nse --symbols SILVERBEES --config config/india_example.json --output results/silverbees
uv run python scripts/sweep_starts.py --csv data/nse/SILVERBEES.csv --config config/india_example.json --output results/silverbees_sweep
```

Run `make check` before calling any code change done.

## Layout

- `src/averaging_down/engine.py`: `Config`, `load_csv`, `run_backtest` (one symbol, one buy-sell cycle), `buy_hold_benchmark`.
- `src/averaging_down/portfolio.py`: runs each symbol independently with a static capital slot and aggregates a daily portfolio curve.
- `src/averaging_down/sweep.py`: `start_date_sweep`, one independent backtest from the first trading day of each month.
- `src/averaging_down/data_adapters.py`: `.NS` mapping, Yahoo download, `clean_ohlcv` (drops zero-volume and invalid rows), provenance JSON.
- `src/averaging_down/reporting.py`: `write_csv` (columns are the union of keys across rows).
- `scripts/`: thin CLIs over the package. `config/`: strategy and portfolio JSON. `docs/METHODOLOGY.md`: exact rules and assumptions.
- `.claude/skills/`: four project skills (data, strategy, backtest, risk). Use them for analysis requests.

## Behaviour to know before changing or interpreting results

- **One cycle per symbol.** After `full_exit` the engine never re-enters, so a single run only describes the first start date. Use `sweep_starts.py` for anything longer.
- **Daily closes.** Signals and fills use the daily close plus `slippage_rate`. At most one averaging buy per bar. The exit is checked before averaging.
- **Trade-log events:** `initial_buy`, `average_buy`, `full_exit`, `blocked_position_cap` (logged every bar the cap blocks a triggered buy) and `blocked_max_rounds` (logged once, the first bar a trigger is hit after the last allowed round).
- **Changing engine maths changes outputs.** Behaviour changes fail `make check`. Regenerate `examples/sample_results/` only when the change is intended, and say so.
- **Buy-and-hold benchmark** matches quantity, not capital, and runs to the strategy's exit date or the data end.
- **Position cap is the lower of** `strategy.max_capital` (Config default 150,000 if omitted) and `total_capital_limit * max_position_weight`. `portfolio_summary.json`'s `per_position_cap` shows only the second, so check `max_capital` too. With `initial_quantity: 100`, stocks above roughly ₹830 cannot fit even the first averaging buy under a 1.5 lakh cap; scale `initial_quantity` to the price (`--set initial_quantity=10`).

## Data rules

- `data/nse/`, `results/` and `sample_output/` are gitignored working folders. `data/sample_prices/` holds synthetic data, not real prices.
- Yahoo Finance is third-party, not NSE. Read `<SYMBOL>.provenance.json` after every download and report dropped rows.
- Never fabricate, forward-fill or interpolate prices. Flag unverified large moves.
- Keep user-provided CSVs untouched and write cleaned copies separately.

## Code conventions

- Python 3.13 (`.python-version`), no runtime dependencies in the core package. yfinance and pandas stay in the `india` extra and are imported lazily.
- Tests use `unittest` in `tests/` and run under both `make test` and pytest. Write the failing test first. Assert hand-derived literals, not values computed by the code under test.
- Scripts and tests add `src/` to `sys.path`, so they also run without an install.
- Ruff config lives in `pyproject.toml`, with a line length of 110.

## Reporting results

- Report open positions and losers, not just exits.
- Give capital committed alongside returns, and compare with buy-and-hold.
- Label hypothetical arithmetic separately from historical backtests.
- End investment-related conclusions with "I'm not a financial advisor."
