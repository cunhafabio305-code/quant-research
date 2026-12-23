"""Read-only importer for Profit/Nelogica OHLC CSV exports."""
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
    "symbol": {"ativo", "ticker", "symbol", "codigo", "contrato"},
    "open": {"open", "abertura", "abr"},
    "high": {"high", "maxima", "maximo", "max"},
    "low": {"low", "minima", "minimo", "min"},
    "close": {"close", "fechamento", "ultimo", "ult"},
}


def _norm(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.strip().lower())
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", value)


def _norm_symbol(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.casefold())


def _number(value: str) -> float:
    text = value.strip().replace(" ", "")
    if not text:
        raise ValueError("campo numérico vazio")
    if "," in text and "." in text:
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")
        else:
            text = text.replace(",", "")
    elif "," in text:
        text = text.replace(",", ".")
    number = float(text)
    if not math.isfinite(number):
        raise ValueError("preço não finito")
    return number


def _timestamp(value: str) -> datetime:
    value = value.strip()
    formats = (
        "%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M",
        "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M",
        "%Y.%m.%d %H:%M:%S", "%Y.%m.%d %H:%M",
    )
    for fmt in formats:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            pass
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"timestamp inválido: {value!r}") from exc
    if parsed.time() == datetime.min.time():
        raise ValueError("data sem componente de horário")
    return parsed


def load_profit_csv(path: str | Path, expected_symbol: str | None = None) -> list[Bar]:
    """Load OHLC bars. If the CSV has a symbol column, optionally filter it."""
    path = Path(path).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"CSV do Profit não encontrado: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        sample = stream.read(8192)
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
        requested = _norm_symbol(expected_symbol) if expected_symbol else None
        symbol_column = selected.get("symbol")
        for line, row in enumerate(reader, 2):
            if not any((value or "").strip() for value in row.values()):
                continue
            if requested and symbol_column:
                row_symbol = _norm_symbol(row.get(symbol_column) or "")
                if row_symbol != requested:
                    continue
            raw_stamp = row[selected["timestamp"]] if "timestamp" in selected else row[selected["date"]]
            if "timestamp" not in selected:
                if "time" not in selected:
                    raise ValueError("CSV contém Data sem Hora; horário não pode ser inferido")
                raw_stamp = f"{raw_stamp} {row[selected['time']]}"
            try:
                stamp = _timestamp(raw_stamp)
                o, h, low, c = (
                    _number(row[selected[key]]) for key in ("open", "high", "low", "close")
                )
            except (TypeError, ValueError) as exc:
                raise ValueError(f"Linha {line}: {exc}") from exc
            if h < max(o, c, low) or low > min(o, c, h):
                raise ValueError(f"Linha {line}: OHLC inconsistente")
            bars.append(Bar(stamp, o, h, low, c))

    if len(bars) < 2:
        raise ValueError("CSV precisa conter pelo menos duas barras para o ativo solicitado")
    bars.sort(key=lambda item: item.timestamp)
    if any(a.timestamp == b.timestamp for a, b in zip(bars, bars[1:])):
        raise ValueError("CSV contém timestamps duplicados para o ativo solicitado")
    return bars
