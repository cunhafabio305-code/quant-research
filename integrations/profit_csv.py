"""Importer for historical OHLC CSV files exported by Profit/Nelogica.

This is a file-based read-only adapter, not a direct Profit API. The official
Profit historical export is manual. Live RTD/DDE or ProfitDLL integration is
a separate deployment step requiring the user's licensed Nelogica product.
"""
from __future__ import annotations

import csv
import math
import re
import unicodedata
from datetime import datetime
from pathlib import Path

from src.quant_engine import Bar


ALIASES = {
    "timestamp": {"timestamp", "datetime", "datahora", "date time"},
    "date": {"data", "date", "dia"},
    "time": {"hora", "horario", "time"},
    "open": {"open", "abertura", "abr"},
    "high": {"high", "maxima", "maximo", "max"},
    "low": {"low", "minima", "minimo", "min"},
    "close": {"close", "fechamento", "ultimo", "ult"},
}


def _norm(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.strip().lower())
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", value)


def _number(value: str) -> float:
    text = value.strip().replace(" ", "")
    if not text:
        raise ValueError("empty numeric field")
    if "," in text and "." in text:
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")
        else:
            text = text.replace(",", "")
    elif "," in text:
        text = text.replace(",", ".")
    return float(text)


def _timestamp(value: str) -> datetime:
    value = value.strip()
    for fmt in ("%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M",
                "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M",
                "%Y.%m.%d %H:%M:%S", "%Y.%m.%d %H:%M"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            pass
    try:
        parsed = datetime.fromisoformat(value)
        if parsed.time() == datetime.min.time():
            raise ValueError("date has no time component")
        return parsed
    except ValueError as exc:
        raise ValueError(f"timestamp inválido ou sem horário: {value!r}") from exc


def load_profit_csv(path: str | Path) -> list[Bar]:
    path = Path(path)
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        sample = stream.read(4096)
        stream.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=";,\t")
        except csv.Error:
            dialect = csv.excel
        reader = csv.DictReader(stream, dialect=dialect)
        if not reader.fieldnames:
            raise ValueError("CSV sem cabeçalho")
        columns = {_norm(name): name for name in reader.fieldnames}
        selected: dict[str, str] = {}
        for target, aliases in ALIASES.items():
            for alias in aliases:
                if alias in columns:
                    selected[target] = columns[alias]
                    break
        for required in ("open", "high", "low", "close"):
            if required not in selected:
                raise ValueError(f"Coluna obrigatória ausente: {required}")
        if "timestamp" not in selected and "date" not in selected:
            raise ValueError("CSV precisa conter Data/Hora ou Timestamp")
        bars: list[Bar] = []
        for line, row in enumerate(reader, 2):
            if not any((value or "").strip() for value in row.values()):
                continue
            raw_stamp = row[selected["timestamp"]] if "timestamp" in selected else row[selected["date"]]
            if "timestamp" not in selected:
                if "time" not in selected:
                    raise ValueError("Coluna Data sem coluna Hora; não é possível inferir o horário")
                raw_stamp = f"{raw_stamp} {row[selected['time']]}"
            try:
                stamp = _timestamp(raw_stamp)
                o, h, low, c = (_number(row[selected[k]]) for k in ("open", "high", "low", "close"))
            except (TypeError, ValueError) as exc:
                raise ValueError(f"Linha {line}: {exc}") from exc
            if not all(math.isfinite(value) for value in (o, h, low, c)):\n                raise ValueError(f"Linha {line}: preço não finito")\n            if h < max(o, c, low) or low > min(o, c, h):
                raise ValueError(f"Linha {line}: OHLC inconsistente")
            bars.append(Bar(stamp, o, h, low, c))
    if len(bars) < 2:
        raise ValueError("CSV precisa conter pelo menos duas barras")
    bars.sort(key=lambda item: item.timestamp)
    if any(a.timestamp == b.timestamp for a, b in zip(bars, bars[1:])):
        raise ValueError("CSV contém timestamps duplicados")
    return bars
