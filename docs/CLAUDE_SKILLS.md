# Claude Code setup

Open Claude Code at the repository root. It reads `CLAUDE.md` (commands, layout, rules) and discovers four project skills under `.claude/skills/`:

| Skill | Use it for |
|---|---|
| `/nse-market-data` | Confirming a symbol, downloading prices, checking data quality and provenance |
| `/averaging-down-strategy` | Explaining the strategy, its maths, and judging a backtest |
| `/multi-stock-backtest` | Running backtests and start-date sweeps on one or more symbols |
| `/portfolio-risk-review` | Capital committed, blocked orders, open losses, sensitivity tests |

A request such as "run the strategy for SILVERBEES" uses all four in order: data, then backtest and sweep, then strategy and risk interpretation.

The skills guide analysis and tool usage. They do not provide market data on their own, place orders or guarantee results.
