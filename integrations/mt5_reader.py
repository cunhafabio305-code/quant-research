"""Read-only MetaTrader 5 market-data adapter.

This module deliberately exposes no order, position, account, or trade methods.
It retrieves only completed bars (start_pos=1) from an already configured MT5
terminal. Broker symbol names must be explicitly configured by the operator.
"""
from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any

from src.quant_engine import Bar

TIMEFRAMES = {"M1": "TIMEFRAME_M1", "M5": "TIMEFRAME_M5", "M15": "TIMEFRAME_M15"}


def _symbol_for(logical_symbol: str) -> str:
    if logical_symbol not in ("WIN", "WDO"):
        raise ValueError("symbol must be WIN or WDO")
    value = os.getenv(f"MT5_SYMBOL_{logical_symbol}", "").strip()
    if not value:
        raise RuntimeError(f"Configure MT5_SYMBOL_{logical_symbol} com o ticker exato exibido no Market Watch.")
    return value


def fetch_closed_bars(logical_symbol: str, timeframe: str = "M15", count: int = 200) -> list[Bar]:
    if timeframe not in TIMEFRAMES:
        raise ValueError("timeframe must be M1, M5 or M15")
    if not 2 <= count <= 5000:
        raise ValueError("count must be between 2 and 5000")
    try:
        import MetaTrader5 as mt5
    except ImportError as exc:
        raise RuntimeError("MetaTrader5 não instalado. Instale requirements-mt5.txt no Windows.") from exc

    terminal_path = os.getenv("MT5_TERMINAL_PATH", "").strip()
    initialized = mt5.initialize(path=terminal_path) if terminal_path else mt5.initialize()
    if not initialized:
        raise RuntimeError(f"MT5 initialize falhou: {mt5.last_error()}")
    try:
        symbol = _symbol_for(logical_symbol)
        if not mt5.symbol_select(symbol, True):
            raise RuntimeError(f"Não foi possível selecionar {symbol}: {mt5.last_error()}")
        rates = mt5.copy_rates_from_pos(symbol, getattr(mt5, TIMEFRAMES[timeframe]), 1, count)
        if rates is None:
            raise RuntimeError(f"copy_rates_from_pos falhou: {mt5.last_error()}")
        if len(rates) < 2:
            raise RuntimeError(f"Histórico insuficiente para {symbol} {timeframe}: {len(rates)} barras")
        bars = [
            Bar(
                timestamp=datetime.fromtimestamp(int(row["time"]), tz=timezone.utc).replace(tzinfo=None),
                open=float(row["open"]), high=float(row["high"]),
                low=float(row["low"]), close=float(row["close"]),
            )
            for row in rates
        ]
        bars.sort(key=lambda item: item.timestamp)
        if any(a.timestamp >= b.timestamp for a, b in zip(bars, bars[1:])):
            raise RuntimeError("MT5 retornou timestamps duplicados ou fora de ordem")
        return bars
    finally:
        mt5.shutdown()
