"""Deterministic OHLC CSV quality checks for Quant Fenix Lab.

The collector timestamp is broker/server time. Set --timezone to the actual
IANA timezone represented by that server before doing clock/session research.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

REQUIRED = {"Timestamp", "Open", "High", "Low", "Close", "TickVolume"}
PRICE_FIELDS = ("Open", "High", "Low", "Close")


def audit_csv(path: str | Path, timezone: str | None = None) -> dict:
    path = Path(path)
    tz = ZoneInfo(timezone) if timezone else None
    rows, errors, timestamps = [], [], []
    with path.open("r", newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing:
            return {"file": str(path), "ok": False, "errors": [f"Missing columns: {sorted(missing)}"]}
        for line, row in enumerate(reader, start=2):
            try:
                raw_stamp = row["Timestamp"].strip()\n                try:\n                    stamp = datetime.fromisoformat(raw_stamp)\n                except ValueError:\n                    stamp = datetime.strptime(raw_stamp, "%Y.%m.%d %H:%M:%S")
                if tz:
                    stamp = stamp.replace(tzinfo=tz) if stamp.tzinfo is None else stamp.astimezone(tz)
                values = {key: float(row[key]) for key in PRICE_FIELDS}
                volume = float(row["TickVolume"])
                if not all(v == v and abs(v) != float("inf") for v in values.values()):
                    raise ValueError("non-finite OHLC")
                if values["High"] < max(values["Open"], values["Close"], values["Low"]):
                    errors.append(f"line {line}: invalid High")
                if values["Low"] > min(values["Open"], values["Close"], values["High"]):
                    errors.append(f"line {line}: invalid Low")
                if volume < 0:
                    errors.append(f"line {line}: negative TickVolume")
                timestamps.append(stamp)
                rows.append(row)
            except (ValueError, TypeError) as exc:
                errors.append(f"line {line}: {exc}")

    counts = Counter(timestamps)
    duplicates = sum(count - 1 for count in counts.values() if count > 1)
    ordered = all(a <= b for a, b in zip(timestamps, timestamps[1:]))
    if duplicates:
        errors.append(f"{duplicates} duplicate timestamp(s)")
    if not ordered:
        errors.append("timestamps are not chronological")
    return {
        "file": str(path), "rows": len(rows), "duplicates": duplicates,
        "chronological": ordered, "timezone_assumption": timezone or "not assigned",
        "ok": not errors, "errors": errors,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", help="CSV file to audit")
    parser.add_argument("--timezone", help="IANA timezone, e.g. America/Sao_Paulo")
    args = parser.parse_args()
    print(json.dumps(audit_csv(args.csv, args.timezone), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
