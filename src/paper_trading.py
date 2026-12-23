"""Deterministic paper-trading simulator. No broker or order routing exists."""
from __future__ import annotations

from dataclasses import asdict, dataclass
import math
from typing import Sequence

from src.quant_engine import Bar


@dataclass
class PaperTrade:
    side: int
    entry_time: str
    exit_time: str
    entry_price: float
    exit_price: float
    gross_points: float
    costs_points: float
    net_points: float


def simulate_next_open(
    bars: Sequence[Bar], signals: Sequence[int],
    fee_points_per_side: float = 0.0,
    slippage_points_per_side: float = 0.0,
) -> dict:
    """Apply close-generated signals at next open; flatten at final open.

    One unit maximum, long/short/flat only. No intrabar stops, partial fills,
    queue priority, market impact, or real orders. Costs apply on each side.
    """
    if len(bars) != len(signals) or len(bars) < 3:
        raise ValueError("bars/signals must have equal length and at least 3 bars")
    if fee_points_per_side < 0 or slippage_points_per_side < 0:
        raise ValueError("costs must be non-negative")
    if any(s not in (-1, 0, 1) for s in signals):
        raise ValueError("signals must be -1, 0 or 1")
    side_cost = fee_points_per_side + slippage_points_per_side
    active = 0
    entry_price = 0.0
    entry_time = ""
    trades: list[PaperTrade] = []
    equity = peak = max_drawdown = 0.0
    curve = []

    for i in range(1, len(bars) - 1):
        target = signals[i - 1]
        price = bars[i].open
        if target != active:
            if active:
                exit_price = price
                gross = active * (exit_price - entry_price)
                costs = 2 * side_cost
                net = gross - costs
                trades.append(PaperTrade(active, entry_time, bars[i].timestamp.isoformat(),
                                         entry_price, exit_price, gross, costs, net))
                equity += net
            if target:
                entry_price = price
                entry_time = bars[i].timestamp.isoformat()
            active = target
        curve.append(equity + (active * (bars[i].open - entry_price) if active else 0.0))
        peak = max(peak, curve[-1])
        max_drawdown = max(max_drawdown, peak - curve[-1])

    if active:
        final = bars[-1]
        gross = active * (final.open - entry_price)
        costs = 2 * side_cost
        net = gross - costs
        trades.append(PaperTrade(active, entry_time, final.timestamp.isoformat(),
                                 entry_price, final.open, gross, costs, net))
        equity += net
    wins = [t.net_points for t in trades if t.net_points > 0]
    losses = [t.net_points for t in trades if t.net_points < 0]
    return {
        "mode": "PAPER_ONLY",
        "real_orders_sent": 0,
        "trades": [asdict(t) for t in trades],
        "trade_count": len(trades),
        "net_points": sum(t.net_points for t in trades),
        "win_rate": len(wins) / len(trades) if trades else 0.0,
        "profit_factor": sum(wins) / abs(sum(losses)) if losses else None,
        "max_drawdown_points": max_drawdown,
        "final_equity_points": equity,
        "limitations": ["bar-open fill assumption", "no intrabar path", "no partial fills or market impact", "not connected to broker"],
    }
