"""Auditable OHLC research backtester.

Signals are computed at bar close and become active at the next bar open.
Returns are open-to-open. The final open forcibly liquidates any position,
charging the exit cost. This is not a tick-level execution simulator.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from statistics import mean, pstdev


@dataclass
class Bar:
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float


@dataclass
class BacktestResult:
    bars: int
    evaluated_returns: int
    trades: int
    net_points: float
    gross_points: float
    costs_points: float
    win_rate: float
    profit_factor: float
    expectancy_points: float
    max_drawdown_points: float
    sharpe_per_bar: float
    exposure: float
    final_equity_points: float


def load_bars(path: str | Path) -> list[Bar]:
    bars: list[Bar] = []
    with Path(path).open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        required = {"Timestamp", "Open", "High", "Low", "Close"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing columns: {sorted(missing)}")
        for line, row in enumerate(reader, 2):
            stamp_text = row["Timestamp"].strip()
            try:
                stamp = datetime.fromisoformat(stamp_text)
            except ValueError:
                stamp = datetime.strptime(stamp_text, "%Y.%m.%d %H:%M:%S")
            o, h, low, c = (float(row[k]) for k in ("Open", "High", "Low", "Close"))
            if not all(math.isfinite(x) for x in (o, h, low, c)):
                raise ValueError(f"Line {line}: non-finite price")
            if h < max(o, c, low) or low > min(o, c, h):
                raise ValueError(f"Line {line}: invalid OHLC")
            bars.append(Bar(stamp, o, h, low, c))
    if len(bars) < 3:
        raise ValueError("At least three bars are required")
    if any(a.timestamp >= b.timestamp for a, b in zip(bars, bars[1:])):
        raise ValueError("Timestamps must be strictly increasing and unique")
    return bars


def sma(values: list[float], period: int, end: int) -> float | None:
    if end + 1 < period:
        return None
    return sum(values[end - period + 1:end + 1]) / period


def sma_crossover_signals(bars: list[Bar], fast: int = 10, slow: int = 30) -> list[int]:
    if fast < 2 or slow <= fast:
        raise ValueError("Require 2 <= fast < slow")
    closes = [bar.close for bar in bars]
    signals = [0] * len(bars)
    for i in range(len(bars)):
        f, s = sma(closes, fast, i), sma(closes, slow, i)
        if f is not None and s is not None:
            signals[i] = 1 if f > s else (-1 if f < s else 0)
    return signals


def backtest(
    bars: list[Bar], signals: list[int], fee_points_per_side: float = 0.0,
    slippage_points_per_side: float = 0.0, point_value: float = 1.0,
) -> BacktestResult:
    if len(bars) != len(signals):
        raise ValueError("signals length must match bars")
    if not all(math.isfinite(x) for x in (fee_points_per_side, slippage_points_per_side, point_value)):
        raise ValueError("Costs and point_value must be finite")
    if fee_points_per_side < 0 or slippage_points_per_side < 0 or point_value <= 0:
        raise ValueError("Costs must be non-negative and point_value positive")
    if any(s not in (-1, 0, 1) for s in signals):
        raise ValueError("Signals must be -1, 0 or 1")

    # Position at open[i] is the signal formed at close[i-1].
    active = 0
    trade_pnls: list[float] = []
    current_trade = 0.0
    in_trade = False
    returns: list[float] = []
    gross_total = costs_total = equity = peak = max_dd = 0.0
    exposure_bars = 0
    cost_side = fee_points_per_side + slippage_points_per_side

    for i in range(1, len(bars) - 1):
        target = signals[i - 1]
        transition = abs(target - active)
        transition_cost = transition * cost_side
        costs_total += transition_cost

        if target != active:
            if in_trade:
                current_trade -= abs(active) * cost_side
                trade_pnls.append(current_trade)
                current_trade, in_trade = 0.0, False
            if target != 0:
                current_trade = -abs(target) * cost_side
                in_trade = True
            active = target

        gross = active * (bars[i + 1].open - bars[i].open)
        gross_total += gross
        if in_trade:
            current_trade += gross
        net = gross - transition_cost
        returns.append(net)
        equity += net
        peak = max(peak, equity)
        max_dd = max(max_dd, peak - equity)
        exposure_bars += int(active != 0)

    # Liquidate at the final available open; no future price movement is assumed.
    if active != 0:
        exit_cost = abs(active) * cost_side
        costs_total += exit_cost
        equity -= exit_cost
        if in_trade:
            current_trade -= exit_cost
            trade_pnls.append(current_trade)
            in_trade = False
        returns.append(-exit_cost)
        peak = max(peak, equity)
        max_dd = max(max_dd, peak - equity)

    wins = [x for x in trade_pnls if x > 0]
    losses = [x for x in trade_pnls if x < 0]
    gross_profit, gross_loss = sum(wins), abs(sum(losses))
    sd = pstdev(returns) if len(returns) > 1 else 0.0
    sharpe = (mean(returns) / sd * math.sqrt(len(returns))) if sd else 0.0
    return BacktestResult(
        bars=len(bars), evaluated_returns=len(returns), trades=len(trade_pnls),
        net_points=sum(returns) * point_value,
        gross_points=gross_total * point_value,
        costs_points=costs_total * point_value,
        win_rate=(len(wins) / len(trade_pnls)) if trade_pnls else 0.0,
        profit_factor=(gross_profit / gross_loss) if gross_loss else (math.inf if gross_profit else 0.0),
        expectancy_points=(mean(trade_pnls) * point_value) if trade_pnls else 0.0,
        max_drawdown_points=max_dd * point_value,
        sharpe_per_bar=sharpe,
        exposure=(exposure_bars / max(1, len(returns))) if returns else 0.0,
        final_equity_points=equity * point_value,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--fast", type=int, default=10)
    parser.add_argument("--slow", type=int, default=30)
    parser.add_argument("--fee-points-side", type=float, default=0.0)
    parser.add_argument("--slippage-points-side", type=float, default=0.0)
    parser.add_argument("--point-value", type=float, default=1.0)
    parser.add_argument("--output", default="backtest_report.json")
    args = parser.parse_args()
    bars = load_bars(args.csv)
    result = backtest(
        bars, sma_crossover_signals(bars, args.fast, args.slow),
        args.fee_points_side, args.slippage_points_side, args.point_value,
    )
    payload = asdict(result)
    payload["profit_factor"] = payload["profit_factor"] if math.isfinite(payload["profit_factor"]) else None
    Path(args.output).write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
