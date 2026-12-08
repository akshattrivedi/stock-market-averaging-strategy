---
name: nse-market-data
description: Prepare and validate historical price data for NSE-listed stocks and ETFs, including Yahoo Finance .NS symbols and user-provided CSVs.
---

# NSE Market Data Preparation

1. Confirm NSE symbol and instrument type. Do not assume a ticker suffix is correct without checking.
2. Use `scripts/fetch_nse_data.py` only when user authorizes/requests a market-data download and `yfinance` is installed. Yahoo Finance is a third-party source, not the NSE.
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
