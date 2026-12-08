# India market data and trading-cost notes

## Data
The optional adapter requests Yahoo Finance symbols by appending `.NS` (for example `RELIANCE.NS`). It writes one CSV per symbol. This provider is third-party and can have gaps, symbol changes, stale values or adjustment differences. It is not an official NSE feed and may be subject to provider terms and rate limits.

For stronger research, source NSE bhavcopy or a licensed market-data provider, maintain a symbol master, preserve delisted securities and corporate-action history, and record retrieval metadata.

## Costs to model
A production-grade Indian trading cost model should consider brokerage, STT, exchange transaction charges, GST, stamp duty, SEBI turnover fees, DP charges on delivery sells, and applicable capital-gains taxes. These vary by broker, segment, order side, holding period and regulation. The repository's generic percentage fee and slippage parameters are only approximations.

## ETFs
For gold ETFs such as GOLDBEES, company financial metrics are not appropriate. Consider tracking difference/error, expense ratio, iNAV/NAV premium/discount, bid-ask spread, trading volume, gold price and INR/USD exposure. Unit prices and whole-unit quantities must be handled accurately.
