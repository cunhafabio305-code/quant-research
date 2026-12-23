"""Read-only MetaTrader 5 market-data adapter.

Only completed bars are returned. No account, position, or order APIs are used.
"""
from __future__ import annotations

import math
import os
from datetime import datetime, timezone

from src.quant_engine import Bar

TIMEFRAMES = {
    "M1": "TIMEFRAME_M1",
    "M5": "TIMEFRAME_M5",
    "M15": "TIMEFRAME_M15",
}


def _symbol_for(logical_symbol: str) -> str:
    if logical_symbol not in ("WIN", "WDO"):
        raise ValueError("symbol precisa ser WIN ou WDO")
    value = os.getenv(f"MT5_SYMBOL_{logical_symbol}", "").strip()
    if not value:
        raise RuntimeError(
            f"Configure MT5_SYMBOL_{logical_symbol} com o ticker exato do Market Watch."
        )
    return value


def fetch_closed_bars(logical_symbol: str, timeframe: str = "M15", count: int = 200) -> list[Bar]:
    if timeframe not in TIMEFRAMES:
        raise ValueError("timeframe precisa ser M1, M5 ou M15")
    if not 2 <= count <= 5000:
        raise ValueError("count precisa estar entre 2 e 5000")

    try:
        import MetaTrader5 as mt5
    except ImportError as exc:
        raise RuntimeError(
            "Pacote MetaTrader5 não instalado. Instale requirements-mt5.txt no Windows."
        ) from exc

    terminal_path = os.getenv("MT5_TERMINAL_PATH", "").strip()
    initialized = mt5.initialize(path=terminal_path) if terminal_path else mt5.initialize()
    if not initialized:
        raise RuntimeError(f"MT5 initialize falhou: {mt5.last_error()}")

    try:
        broker_symbol = _symbol_for(logical_symbol)
        if not mt5.symbol_select(broker_symbol, True):
            raise RuntimeError(f"Não foi possível selecionar {broker_symbol}: {mt5.last_error()}")
        rates = mt5.copy_rates_from_pos(
            broker_symbol, getattr(mt5, TIMEFRAMES[timeframe]), 1, count
        )
        if rates is None:
            raise RuntimeError(f"copy_rates_from_pos falhou: {mt5.last_error()}")
        if len(rates) < count:
            raise RuntimeError(
                f"Histórico insuficiente para {broker_symbol} {timeframe}: "
                f"solicitadas {count}, recebidas {len(rates)}. Abra/baixe mais histórico no MT5."
            )

        bars = []
        for row in rates:
            values = [float(row[key]) for key in ("open", "high", "low", "close")]
            if not all(math.isfinite(value) for value in values):
                raise RuntimeError("MT5 retornou preço não finito")
            o, h, low, c = values
            if h < max(o, c, low) or low > min(o, c, h):
                raise RuntimeError("MT5 retornou candle OHLC inconsistente")
            bars.append(
                Bar(
                    timestamp=datetime.fromtimestamp(
                        int(row["time"]), tz=timezone.utc
                    ).replace(tzinfo=None),
                    open=o, high=h, low=low, close=c,
                )
            )
        bars.sort(key=lambda item: item.timestamp)
        if any(a.timestamp >= b.timestamp for a, b in zip(bars, bars[1:])):
            raise RuntimeError("MT5 retornou timestamps duplicados ou fora de ordem")
        return bars
    finally:
        mt5.shutdown()
