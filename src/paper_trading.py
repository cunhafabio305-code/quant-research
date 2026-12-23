"""Deterministic paper simulator. No broker or order routing exists."""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from statistics import mean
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
    bars: Sequence[Bar],
    signals: Sequence[int],
    fee_points_per_side: float = 0.0,
    slippage_points_per_side: float = 0.0,
) -> dict:
    """Apply a close signal at next bar open; flatten at the final available open.

    Assumes one unit, no intrabar stops, partial fills, queue priority, market
    impact, or live execution. Costs are charged on entry and exit.
    """
    if len(bars) != len(signals) or len(bars) < 3:
        raise ValueError("bars/signals precisam ter mesmo tamanho e pelo menos 3 barras")
    if not all(math.isfinite(x) for x in (fee_points_per_side, slippage_points_per_side)):
        raise ValueError("custos precisam ser finitos")
    if fee_points_per_side < 0 or slippage_points_per_side < 0:
        raise ValueError("custos não podem ser negativos")
    if any(signal not in (-1, 0, 1) for signal in signals):
        raise ValueError("sinais precisam ser -1, 0 ou 1")
    if any(a.timestamp >= b.timestamp for a, b in zip(bars, bars[1:])):
        raise ValueError("barras precisam estar ordenadas e sem timestamps duplicados")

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
                gross = active * (price - entry_price)
                costs = 2 * side_cost
                net = gross - costs
                trades.append(PaperTrade(
                    active, entry_time, bars[i].timestamp.isoformat(),
                    entry_price, price, gross, costs, net
                ))
                equity += net
            if target:
                entry_price = price
                entry_time = bars[i].timestamp.isoformat()
            active = target

        marked_equity = equity + (
            active * (price - entry_price) - side_cost if active else 0.0
        )
        curve.append(marked_equity)
        peak = max(peak, marked_equity)
        max_drawdown = max(max_drawdown, peak - marked_equity)

    if active:
        final = bars[-1]
        gross = active * (final.open - entry_price)
        costs = 2 * side_cost
        net = gross - costs
        trades.append(PaperTrade(
            active, entry_time, final.timestamp.isoformat(),
            entry_price, final.open, gross, costs, net
        ))
        equity += net
        peak = max(peak, equity)
        max_drawdown = max(max_drawdown, peak - equity)

    wins = [trade.net_points for trade in trades if trade.net_points > 0]
    losses = [trade.net_points for trade in trades if trade.net_points < 0]
    return {
        "mode": "PAPER_ONLY",
        "real_orders_sent": 0,
        "trades": [asdict(trade) for trade in trades],
        "trade_count": len(trades),
        "net_points": sum(trade.net_points for trade in trades),
        "win_rate": len(wins) / len(trades) if trades else 0.0,
        "profit_factor": sum(wins) / abs(sum(losses)) if losses else None,
        "expectancy_points": mean([trade.net_points for trade in trades]) if trades else 0.0,
        "max_drawdown_points": max_drawdown,
        "final_equity_points": equity,
        "limitations": [
            "fills at next bar open assumption",
            "no intrabar price path or stop/target ordering",
            "no partial fills, queue, latency or market impact",
            "not connected to broker; no real orders sent",
        ],
    }
