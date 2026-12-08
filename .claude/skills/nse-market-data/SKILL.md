---
name: nse-market-data
description: Use when downloading, preparing or validating historical prices for NSE-listed stocks and ETFs, from Yahoo Finance .NS tickers or user-provided CSVs, before any backtest.
---

# NSE Market Data Preparation

1. Confirm NSE symbol and instrument type. Do not assume a ticker suffix is correct without checking.
2. Use `uv run python scripts/fetch_nse_data.py --symbols X --start YYYY-MM-DD --end YYYY-MM-DD --output data/nse` only when the user requests a market-data download (it needs `uv sync --extra india`). Yahoo Finance is a third-party source, not the NSE. Confirm the instrument with `yfinance.Ticker("<X>.NS").info` (longName, exchange, currency, first trade date).
   The download drops zero-volume rows (placeholder prints on holidays or special sessions, not fill prices) and invalid closes, and writes `<SYMBOL>.provenance.json` listing every dropped date with its reason. Read that file and report the drops.
3. For a provided CSV, preserve the original file and create cleaned copies separately.
4. Validate:
   - `date` and `close` columns exist
   - dates are chronological and unique
   - closes are numeric, finite and positive
   - missing dates and stale observations are identified
   - price adjustment method is documented
5. Never mix adjusted close and raw close in one series.
6. Explain that adjusted close is useful for return analysis but not necessarily an executable fill price. Split-adjusted OHLC data plus separate dividend modeling is preferable for execution studies.
7. Record provider, download date, ticker mapping, requested date range and any transformations.
8. Never silently forward-fill missing prices or fabricate prices.
9. Check large daily moves (for example over 10%) against another source or the user before treating them as real; report any you could not verify.
