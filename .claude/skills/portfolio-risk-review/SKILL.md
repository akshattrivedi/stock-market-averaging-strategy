---
name: portfolio-risk-review
description: Use when reviewing the risk of an averaging-down backtest: capital committed, concentration, round and capital limits, drawdowns, open positions and adverse scenarios.
---

# Portfolio Risk Reviewer

Before interpreting a result, verify:
- hard total capital limit
- maximum position weight / per-position cap
- maximum concurrent positions
- finite maximum averaging buys
- fee and slippage assumptions
- instrument liquidity and price gaps

Report:
1. Peak simultaneous committed capital.
2. Highest single-position commitment and weight.
3. Maximum portfolio drawdown and time underwater if available.
4. Rejected orders: `blocked_position_cap` (capital limit) and `blocked_max_rounds` (round limit) events in the trade logs, plus `blocked_orders` per start in `sweep.csv`.
5. Open positions and unrealized P&L at period end.
6. Sensitivity to lower target, higher friction, fewer averaging rounds and a smaller capital cap: rerun `scripts/sweep_starts.py` with `--set` overrides (for example `--set max_capital=100000`) and compare the `sweep_summary.json` files.
7. For the worst open position, the cash the next averaging buy would need and whether the cap would block it.

Do not equate a 10% exit target with downside protection. A position may never reach the exit threshold. Explain that portfolio capital limits can prevent some intended averaging orders.
