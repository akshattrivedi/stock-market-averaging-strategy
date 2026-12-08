---
name: portfolio-risk-review
description: Review capital usage, concentration, averaging limits, drawdowns and adverse scenarios for the doubling-quantity averaging strategy.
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
4. Rejected orders due to capital/position/round limits.
5. Open positions and unrealized P&L at period end.
6. Sensitivity to lower target, higher friction and fewer averaging rounds.

Do not equate a 10% exit target with downside protection. A position may never reach the exit threshold. Explain that portfolio capital limits can prevent some intended averaging orders.
