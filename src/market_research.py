"""Descriptive, timestamp-aligned WIN/WDO M15 scan.

All clock-hour buckets are broker/server timestamp hours, not Brasília time.
The paired return correlation uses consecutive 15-minute intervals present in
both files; it is descriptive and is not a trading signal or causal result.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean, median


def parse_timestamp(value: str) -> datetime:
    value = value.strip()
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        for fmt in ("%Y.%m.%d %H:%M:%S", "%Y.%m.%d %H:%M"):
            try:
                return datetime.strptime(value, fmt)
            except ValueError:
                continue
        raise ValueError(f"timestamp inválido: {value!r}")


def load_rows(path: str | Path) -> list[dict]:
    with Path(path).open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        required = {"Timestamp", "Open", "High", "Low", "Close"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path}: missing columns {sorted(missing)}")
        rows = []
        for line, row in enumerate(reader, 2):
            stamp = parse_timestamp(row["Timestamp"])
            o, h, low, c = (float(row[k]) for k in ("Open", "High", "Low", "Close"))
            if not all(math.isfinite(v) for v in (o, h, low, c)) or o <= 0:
                raise ValueError(f"{path}:{line}: invalid OHLC")
            if h < max(o, c, low) or low > min(o, c, h):
                raise ValueError(f"{path}:{line}: invalid OHLC ordering")
            rows.append({"timestamp": stamp, "open": o, "high": h, "low": low, "close": c})
    if any(a["timestamp"] >= b["timestamp"] for a, b in zip(rows, rows[1:])):
        raise ValueError(f"{path}: timestamps must be strictly increasing")
    return rows


def pearson(x: list[float], y: list[float]) -> float | None:
    if len(x) != len(y) or len(x) < 2:
        return None
    mx, my = mean(x), mean(y)
    vx = sum((v - mx) ** 2 for v in x)
    vy = sum((v - my) ** 2 for v in y)
    if vx == 0 or vy == 0:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(vx * vy)


def hourly_summary(rows: list[dict]) -> dict:
    buckets: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        buckets[row["timestamp"].strftime("%H")].append(row)
    output = {}
    for hour, values in sorted(buckets.items()):
        ranges = [r["high"] - r["low"] for r in values]
        abs_returns = [abs(r["close"] / r["open"] - 1.0) * 100 for r in values]
        output[hour] = {
            "bars": len(values),
            "mean_range": round(mean(ranges), 6),
            "median_range": round(median(ranges), 6),
            "mean_abs_candle_return_pct": round(mean(abs_returns), 6),
        }
    return output


def scan(win_path: str | Path, wdo_path: str | Path) -> dict:
    win, wdo = load_rows(win_path), load_rows(wdo_path)
    wdo_by_time = {r["timestamp"]: r for r in wdo}
    win_returns, wdo_returns = [], []
    for previous, current in zip(win, win[1:]):
        if (current["timestamp"] - previous["timestamp"]).total_seconds() != 900:
            continue
        wdo_previous = wdo_by_time.get(previous["timestamp"])
        wdo_current = wdo_by_time.get(current["timestamp"])
        if wdo_previous is None or wdo_current is None:
            continue
        win_returns.append(current["open"] / previous["open"] - 1.0)
        wdo_returns.append(wdo_current["open"] / wdo_previous["open"] - 1.0)

    return {
        "method": {
            "clock_basis": "timestamp as stored in source CSV; broker timezone not established",
            "hourly_metrics": "mean and median OHLC range; mean absolute close/open return",
            "paired_returns": "open-to-open returns over exact consecutive 15-minute intervals present in both files",
            "interpretation": "descriptive only; no causal inference, strategy PnL, or execution costs",
        },
        "WIN": {
            "bars": len(win), "first_timestamp": win[0]["timestamp"].isoformat(),
            "last_timestamp": win[-1]["timestamp"].isoformat(),
            "hourly": hourly_summary(win),
        },
        "WDO": {
            "bars": len(wdo), "first_timestamp": wdo[0]["timestamp"].isoformat(),
            "last_timestamp": wdo[-1]["timestamp"].isoformat(),
            "hourly": hourly_summary(wdo),
        },
        "cross_market": {
            "paired_15m_intervals": len(win_returns),
            "pearson_open_to_open_return_correlation": (
                round(pearson(win_returns, wdo_returns), 6)
                if pearson(win_returns, wdo_returns) is not None else None
            ),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--win", default="data/WIN_M15_Data_Full.csv")
    parser.add_argument("--wdo", default="data/WDO_M15_Data_Full.csv")
    parser.add_argument("--output", default="reports/initial_market_scan.json")
    args = parser.parse_args()
    result = scan(args.win, args.wdo)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
