# Methodology and assumptions

## Signal rules
The first purchase is made at the first available close. The first additional purchase is triggered at 80% of the first purchase fill. Each later trigger is 80% of the previous averaging purchase fill. The first additional quantity equals initial quantity; later additional quantities double.

## Blocked orders
A triggered averaging buy that would exceed the position's capital cap is not filled and is logged as `blocked_position_cap` on every bar the trigger stays hit. When the maximum number of averaging buys has been used and the price reaches the next trigger, the engine logs `blocked_max_rounds` once (the first such bar) and buys nothing.

## Re-entry
Each symbol runs one cycle: initial buy, optional averaging buys, one full exit. After the exit the engine stays flat until the data ends. Use the start-date sweep to study more than one entry.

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

## Start-date sweep
`scripts/sweep_starts.py` runs an independent backtest starting on the first trading day of each calendar month, using that month's start and all later data. Each row reports status, averaging buys, capital committed, days held (to the exit or the data end), realized or unrealized result, the buy-and-hold return over the same window, maximum position drawdown and blocked orders. With a `{strategy, portfolio}` config, the capital cap is `min(max_capital, total_capital_limit * max_position_weight)`, as for a one-symbol portfolio run. Starts are not combined into one account.

## Data quality
Downloads drop rows with zero traded volume (placeholder prints, often on holidays or special sessions, which are not fillable prices) and rows with missing or non-positive closes. Missing days are never filled in. Each drop is listed in `<SYMBOL>.provenance.json`.

Yahoo Finance via yfinance is a convenience source, not official NSE data. Validate symbol mapping, missing observations, adjusted-price methodology, corporate actions, suspensions and delistings. Adjusted close is not necessarily a historical executable price.
