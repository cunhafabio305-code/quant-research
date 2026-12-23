"""Read-only smoke test for configured MT5 and Profit CSV data sources."""
from __future__ import annotations

import argparse
import os

from dotenv import load_dotenv

from integrations.mt5_reader import fetch_closed_bars
from integrations.profit_csv import load_profit_csv

load_dotenv()


def report(label: str, bars) -> None:
    first, last = bars[0], bars[-1]
    print(f"[OK] {label}: {len(bars)} candles")
    print(f"     first={first.timestamp.isoformat()}  last={last.timestamp.isoformat()}")
    print(
        "     last OHLC="
        f"O:{last.open:g} H:{last.high:g} L:{last.low:g} C:{last.close:g}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeframe", choices=["M1", "M5", "M15"], default="M15")
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--skip-mt5", action="store_true")
    parser.add_argument("--skip-profit", action="store_true")
    args = parser.parse_args()
    if not 2 <= args.count <= 5000:
        parser.error("--count precisa estar entre 2 e 5000")

    failures = 0
    for symbol in ("WIN", "WDO"):
        if not args.skip_mt5:
            try:
                bars = fetch_closed_bars(symbol, args.timeframe, args.count)
                report(f"MT5 {symbol}", bars)
            except Exception as exc:
                failures += 1
                print(f"[ERRO] MT5 {symbol}: {type(exc).__name__}: {exc}")

        if not args.skip_profit:
            try:
                path = os.getenv(f"PROFIT_CSV_{symbol}", "").strip()
                if not path:
                    raise RuntimeError(f"Configure PROFIT_CSV_{symbol} no .env")
                expected = os.getenv(f"PROFIT_SYMBOL_{symbol}", "").strip() or None
                configured_tf = os.getenv("PROFIT_TIMEFRAME", "").strip().upper()
                if configured_tf and configured_tf != args.timeframe:
                    raise RuntimeError(
                        f"CSV configurado como {configured_tf}, solicitado {args.timeframe}"
                    )
                bars = load_profit_csv(path, expected_symbol=expected)
                bars = bars[-args.count:]
                report(f"Profit CSV {symbol}", bars)
            except Exception as exc:
                failures += 1
                print(f"[ERRO] Profit CSV {symbol}: {type(exc).__name__}: {exc}")

    print(f"\nResultado: {failures} fonte(s) com falha.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
