"""Price-data adapters: NSE symbol mapping, Yahoo Finance download and CSV validation."""

from __future__ import annotations

import csv
import datetime as dt
import json
import math
import os


def normalize_nse_symbol(symbol: str) -> str:
    """Map an NSE symbol to its Yahoo Finance ticker (``RELIANCE`` -> ``RELIANCE.NS``)."""
    s = symbol.strip().upper()
    if not s:
        raise ValueError("Empty symbol")
    return s if "." in s else s + ".NS"


def clean_ohlcv(records: list[dict]) -> tuple[list[dict], list[dict]]:
    """Turn OHLCV records into ``date,close`` rows, dropping prices that are not tradeable.

    Dropped, and reported with a reason:
    - ``zero_volume``: no units traded, so the close is a placeholder print, not a fill price.
    - ``invalid_close``: missing, non-finite or non-positive close.

    A missing volume (``None``) is kept: some sources do not report volume.
    Nothing is forward-filled or interpolated.
    """
    rows, dropped = [], []
    for rec in records:
        date = str(rec["date"])
        close = rec.get("close")
        try:
            close = float(close)
        except (TypeError, ValueError):
            close = math.nan
        if not math.isfinite(close) or close <= 0:
            dropped.append({"date": date, "reason": "invalid_close"})
            continue
        volume = rec.get("volume")
        if volume is not None and not (isinstance(volume, float) and math.isnan(volume)) and volume == 0:
            dropped.append({"date": date, "reason": "zero_volume"})
            continue
        rows.append({"date": date, "close": close})
    return rows, dropped


def fetch_yahoo_nse(symbols, start, end, output_dir, auto_adjust=True):
    """Download daily prices for NSE symbols from Yahoo Finance into ``<output_dir>/<SYMBOL>.csv``.

    Each CSV gets a ``<SYMBOL>.provenance.json`` next to it recording the provider,
    download date, ticker, requested and actual range, adjustment and dropped rows.
    """
    try:
        import yfinance as yf
    except ImportError as exc:
        raise RuntimeError("Install optional dependency with: uv sync --extra india") from exc
    os.makedirs(output_dir, exist_ok=True)
    results = {}
    for raw in symbols:
        ticker = normalize_nse_symbol(raw)
        frame = yf.download(
            ticker, start=start, end=end, auto_adjust=auto_adjust, progress=False, threads=False
        )
        if frame is None or frame.empty:
            results[raw] = {"status": "no_data", "ticker": ticker}
            continue
        # yfinance may return MultiIndex columns even for one ticker.
        if hasattr(frame.columns, "levels"):
            frame.columns = frame.columns.get_level_values(0)
        records = [
            {
                "date": idx.strftime("%Y-%m-%d"),
                "open": r.get("Open"),
                "high": r.get("High"),
                "low": r.get("Low"),
                "close": r.get("Close"),
                "volume": r.get("Volume"),
            }
            for idx, r in frame.to_dict("index").items()
        ]
        rows, dropped = clean_ohlcv(records)
        symbol = raw.upper()
        path = os.path.join(output_dir, symbol + ".csv")
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["date", "close"])
            for row in rows:
                w.writerow([row["date"], f"{row['close']:.8f}"])
        provenance = {
            "symbol": symbol,
            "ticker": ticker,
            "provider": f"Yahoo Finance via yfinance {getattr(yf, '__version__', '?')}",
            "provider_note": "third-party source, not official NSE data",
            "downloaded": dt.date.today().isoformat(),
            "requested_range": {"start": start, "end_exclusive": end},
            "actual_range": {
                "first": rows[0]["date"] if rows else None,
                "last": rows[-1]["date"] if rows else None,
            },
            "auto_adjust": auto_adjust,
            "rows_downloaded": len(records),
            "rows_written": len(rows),
            "dropped": dropped,
        }
        with open(os.path.join(output_dir, symbol + ".provenance.json"), "w", encoding="utf-8") as f:
            json.dump(provenance, f, indent=2)
        results[raw] = {"status": "downloaded", "file": path, **provenance}
    return results


def validate_symbol_csv(path):
    """Load a ``date,close`` CSV with the engine's validation and report its range."""
    from .engine import load_csv

    rows = load_csv(path)
    return {
        "file": path,
        "rows": len(rows),
        "first_date": rows[0]["date"] if rows else None,
        "last_date": rows[-1]["date"] if rows else None,
    }
