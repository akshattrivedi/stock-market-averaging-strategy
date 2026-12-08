from __future__ import annotations

import csv
import math
from collections.abc import Iterable
from dataclasses import dataclass


@dataclass
class Config:
    initial_quantity: int = 100
    decline_fraction: float = 0.20
    target_return: float = 0.10
    max_additional_buys: int = 5
    max_capital: float = 150000.0
    buy_fee_rate: float = 0.0
    sell_fee_rate: float = 0.0
    slippage_rate: float = 0.0

    def validate(self):
        if self.initial_quantity <= 0:
            raise ValueError("initial_quantity must be positive")
        if not 0 < self.decline_fraction < 1:
            raise ValueError("decline_fraction must be in (0,1)")
        if self.target_return < 0:
            raise ValueError("target_return cannot be negative")
        if self.max_additional_buys < 0:
            raise ValueError("max_additional_buys cannot be negative")
        if self.max_capital <= 0:
            raise ValueError("max_capital must be positive")
        for key in ("buy_fee_rate", "sell_fee_rate", "slippage_rate"):
            if not 0 <= getattr(self, key) < 1:
                raise ValueError(f"{key} must be in [0,1)")


def target_market_price(cost, shares, target, sell_fee, slippage):
    if shares <= 0:
        return None
    return cost * (1 + target) / (shares * (1 - sell_fee) * (1 - slippage))


def load_csv(path):
    rows, seen = [], set()
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not {"date", "close"}.issubset(reader.fieldnames):
            raise ValueError("CSV must contain date and close columns")
        for line, row in enumerate(reader, 2):
            date = row["date"].strip()
            if not date:
                raise ValueError(f"Missing date on line {line}")
            if date in seen:
                raise ValueError(f"Duplicate date {date}")
            seen.add(date)
            price = float(row["close"])
            if not math.isfinite(price) or price <= 0:
                raise ValueError(f"Invalid close on line {line}")
            rows.append({"date": date, "close": price})
    return sorted(rows, key=lambda r: r["date"])


def run_backtest(rows: Iterable[dict], config: Config):
    config.validate()
    data = sorted(rows, key=lambda r: str(r["date"]))
    if not data:
        raise ValueError("No price rows")
    shares = 0
    cost = 0.0
    add_buys = 0
    next_qty = config.initial_quantity
    next_trigger = None
    status = "no_position"
    events = []
    curve = []
    exit_date = None
    exit_fill = None
    realized = None
    peak_value = 0.0
    max_dd = 0.0
    round_limit_logged = False
    for row in data:
        date, price = str(row["date"]), float(row["close"])
        if not math.isfinite(price) or price <= 0:
            raise ValueError(f"Invalid close at {date}")
        if status == "no_position":
            fill = price * (1 + config.slippage_rate)
            qty = config.initial_quantity
            buy_cost = qty * fill * (1 + config.buy_fee_rate)
            if buy_cost <= config.max_capital:
                shares, cost, status = qty, buy_cost, "open"
                next_trigger = fill * (1 - config.decline_fraction)
                events.append(
                    {
                        "date": date,
                        "event": "initial_buy",
                        "market_price": price,
                        "fill_price": fill,
                        "quantity": qty,
                        "total_shares": shares,
                        "total_cost": cost,
                    }
                )
            else:
                status = "initial_blocked"
        elif status == "open":
            target = target_market_price(
                cost, shares, config.target_return, config.sell_fee_rate, config.slippage_rate
            )
            if price >= target:
                fill = price * (1 - config.slippage_rate)
                proceeds = shares * fill * (1 - config.sell_fee_rate)
                realized = proceeds - cost
                exit_date = date
                exit_fill = fill
                events.append(
                    {
                        "date": date,
                        "event": "full_exit",
                        "market_price": price,
                        "fill_price": fill,
                        "quantity": shares,
                        "total_shares": 0,
                        "total_cost": cost,
                        "proceeds": proceeds,
                        "realized_pnl": realized,
                    }
                )
                shares = 0
                status = "exited"
            elif add_buys >= config.max_additional_buys and price <= next_trigger:
                if not round_limit_logged:
                    events.append(
                        {
                            "date": date,
                            "event": "blocked_max_rounds",
                            "market_price": price,
                            "quantity": next_qty,
                            "total_shares": shares,
                            "total_cost": cost,
                        }
                    )
                    round_limit_logged = True
            elif price <= next_trigger:
                qty = next_qty
                fill = price * (1 + config.slippage_rate)
                buy_cost = qty * fill * (1 + config.buy_fee_rate)
                if cost + buy_cost <= config.max_capital:
                    shares += qty
                    cost += buy_cost
                    add_buys += 1
                    next_qty *= 2
                    next_trigger = fill * (1 - config.decline_fraction)
                    events.append(
                        {
                            "date": date,
                            "event": "average_buy",
                            "market_price": price,
                            "fill_price": fill,
                            "quantity": qty,
                            "total_shares": shares,
                            "total_cost": cost,
                        }
                    )
                else:
                    events.append(
                        {
                            "date": date,
                            "event": "blocked_position_cap",
                            "market_price": price,
                            "quantity": qty,
                            "total_shares": shares,
                            "total_cost": cost,
                            "required_cash": buy_cost,
                        }
                    )
        value = shares * price
        if shares:
            peak_value = max(peak_value, value)
            if peak_value:
                max_dd = max(max_dd, (peak_value - value) / peak_value)
        curve.append(
            {
                "date": date,
                "close": price,
                "shares": shares,
                "cost": round(cost, 6),
                "market_value": round(value, 6),
                "unrealized_pnl": round(value - cost, 6) if shares else 0.0,
            }
        )
    last = float(data[-1]["close"])
    market_value = shares * last
    target = (
        target_market_price(cost, shares, config.target_return, config.sell_fee_rate, config.slippage_rate)
        if shares
        else None
    )
    summary = {
        "status": status,
        "start_date": str(data[0]["date"]),
        "end_date": str(data[-1]["date"]),
        "exit_date": exit_date,
        "exit_fill_price": exit_fill,
        "additional_buys": add_buys,
        "shares_open": shares,
        "total_buy_cash_outlay": round(cost, 6),
        "average_cost": round(cost / shares, 6) if shares else None,
        "last_close": last,
        "open_market_value": round(market_value, 6),
        "unrealized_pnl": round(market_value - cost, 6) if shares else 0.0,
        "target_exit_market_price": round(target, 6) if target else None,
        "realized_pnl": round(realized, 6) if realized is not None else None,
        "realized_return": round(realized / cost, 6) if realized is not None and cost else None,
        "max_position_market_value_drawdown": round(max_dd, 6),
        "max_capital_committed": round(cost, 6),
    }
    return summary, events, curve


def buy_hold_benchmark(rows, initial_quantity, buy_fee=0.0, sell_fee=0.0, slippage=0.0, end_date=None):
    data = [
        r
        for r in sorted(rows, key=lambda r: str(r["date"]))
        if end_date is None or str(r["date"]) <= str(end_date)
    ]
    if not data:
        return {}
    p0, plast = float(data[0]["close"]), float(data[-1]["close"])
    buy_fill = p0 * (1 + slippage)
    sell_fill = plast * (1 - slippage)
    invested = initial_quantity * buy_fill * (1 + buy_fee)
    proceeds = initial_quantity * sell_fill * (1 - sell_fee)
    return {
        "start_date": str(data[0]["date"]),
        "end_date": str(data[-1]["date"]),
        "shares": initial_quantity,
        "invested": round(invested, 6),
        "ending_value": round(initial_quantity * plast, 6),
        "net_proceeds": round(proceeds, 6),
        "pnl": round(proceeds - invested, 6),
        "return": round((proceeds - invested) / invested, 6),
    }
