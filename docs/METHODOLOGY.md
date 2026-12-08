# Methodology and assumptions

## Signal rules
The first purchase is made at the first available close. The first additional purchase is triggered at 80% of the first purchase fill. Each later trigger is 80% of the previous averaging purchase fill. The first additional quantity equals initial quantity; later additional quantities double.

## Fill assumptions
The engine uses daily close-based signals and same-close fills with configured percentage slippage. This is not a realistic order-book execution model. At most one additional buy is processed per symbol per daily bar. Exit is checked before averaging on a bar.

## Exit
Required market close solves:
`shares * market_close * (1-slippage) * (1-sell_fee) >= cumulative_buy_cash_outlay * (1+target_return)`.

## Buy-and-hold benchmark
Benchmark buys the same initial quantity on the first date at modeled buy fill and holds until the strategy's exit date or data end. Net proceeds include configured sell fee and slippage. Strategy and benchmark use the same per-share initial quantity, not equal capital. This is a quantity-matched benchmark; consider also building an equal-capital benchmark before drawing conclusions.

## Portfolio aggregation
Each symbol is independently simulated with a per-position cap equal to `total_capital_limit * max_position_weight`. Daily committed capital and market value are aggregated across symbols. Concurrent-position limits are monitored and reported, not used to suppress orders based on same-day event sequencing. This is not a fully event-driven cash allocator. Do not interpret aggregate reports as a broker-ready portfolio simulation.

## Metrics
Position drawdown is peak-to-trough decline in position market value while open. Portfolio drawdown is calculated on configured starting capital plus cumulative realized P&L and open-position mark-to-market P&L. It assumes the configured capital is the account's starting equity; idle cash earns no return.

## Data quality
Yahoo Finance via yfinance is a convenience source, not official NSE data. Validate symbol mapping, missing observations, adjusted-price methodology, corporate actions, suspensions and delistings. Adjusted close is not necessarily a historical executable price.
