from __future__ import annotations
import csv, os
from datetime import datetime

def normalize_nse_symbol(symbol: str) -> str:
    s = symbol.strip().upper()
    if not s: raise ValueError("Empty symbol")
    return s if "." in s else s + ".NS"

def fetch_yahoo_nse(symbols, start, end, output_dir, auto_adjust=True):
    try:
        import yfinance as yf
    except ImportError as exc:
        raise RuntimeError("Install optional dependency with: pip install -e '.[india]'") from exc
    os.makedirs(output_dir, exist_ok=True)
    results = {}
    for raw in symbols:
        ticker = normalize_nse_symbol(raw)
        frame = yf.download(ticker, start=start, end=end, auto_adjust=auto_adjust,
                            progress=False, threads=False)
        if frame is None or frame.empty:
            results[raw] = {"status":"no_data","ticker":ticker}
            continue
        # yfinance may return MultiIndex columns even for one ticker.
        close = frame["Close"]
        if hasattr(close, "columns"):
            close = close.iloc[:,0]
        path = os.path.join(output_dir, raw.upper()+".csv")
        with open(path,"w",newline="",encoding="utf-8") as f:
            w=csv.writer(f); w.writerow(["date","close"])
            for idx,val in close.items():
                if val is not None:
                    try:
                        price=float(val)
                        if price > 0:
                            w.writerow([idx.strftime("%Y-%m-%d"),f"{price:.8f}"])
                    except (TypeError,ValueError):
                        continue
        results[raw]={"status":"downloaded","ticker":ticker,"file":path,"rows":len(frame),
                      "provider":"Yahoo Finance via yfinance","auto_adjust":auto_adjust}
    return results

def validate_symbol_csv(path):
    from .engine import load_csv
    rows=load_csv(path)
    return {"file":path,"rows":len(rows),"first_date":rows[0]["date"] if rows else None,
            "last_date":rows[-1]["date"] if rows else None}
