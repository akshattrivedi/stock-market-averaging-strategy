#!/usr/bin/env python3
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from averaging_down.data_adapters import fetch_yahoo_nse


def main():
    p = argparse.ArgumentParser(description="Download NSE history through Yahoo Finance/yfinance")
    p.add_argument("--symbols", required=True, help="Comma-separated NSE symbols, e.g. RELIANCE,TCS")
    p.add_argument("--start", required=True, help="YYYY-MM-DD")
    p.add_argument("--end", required=True, help="YYYY-MM-DD (exclusive)")
    p.add_argument("--output", default="data/nse")
    p.add_argument("--raw-close", action="store_true", help="Disable yfinance auto_adjust")
    a = p.parse_args()
    results = fetch_yahoo_nse(
        [x.strip() for x in a.symbols.split(",") if x.strip()], a.start, a.end, a.output, not a.raw_close
    )
    print(json.dumps(results, indent=2))
    if any(x["status"] != "downloaded" for x in results.values()):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
