#!/usr/bin/env python3
"""
Collect market price data for a list of symbols (US + EU) using yfinance.
Outputs CSV to data/raw/market_data.csv with columns: date,symbol,close,returns
"""

import argparse
import os
import sys
from typing import List

import pandas as pd

try:
    import yfinance as yf
except Exception as e:
    raise SystemExit(
        "yfinance is required. Install with `pip install yfinance`.\n" + str(e)
    )


def collect_prices(symbols: List[str], start: str, end: str) -> pd.DataFrame:
    frames = []
    for sym in symbols:
        try:
            df = yf.download(sym, start=start, end=end, progress=False)
            if df.empty:
                continue

            # Check if Close column exists
            if "Close" not in df.columns:
                # Try alternative column names
                close_col = None
                for col in ["close", "Close", "CLOSE"]:
                    if col in df.columns:
                        close_col = col
                        break

                if close_col is None:
                    # No close column found, skip this symbol
                    continue

                df = df.rename(columns={close_col: "close"})[["close"]]
            else:
                df = df.rename(columns={"Close": "close"})[["close"]]

            df.index.name = "date"
            df = df.reset_index()
            df["symbol"] = sym
            frames.append(df)
        except Exception:
            # Skip symbols that cause errors
            continue

    if not frames:
        return pd.DataFrame(columns=["date", "symbol", "close", "returns"])

    out = pd.concat(frames, ignore_index=True)
    out = out.sort_values(["symbol", "date"])  # compute returns per symbol
    out["returns"] = out.groupby("symbol")["close"].pct_change().astype(float)
    return out


def main():
    parser = argparse.ArgumentParser(description="Collect market data via yfinance")
    parser.add_argument(
        "--symbols",
        type=str,
        default="XLE,SPY,QQQ,EZU,VGK",
        help="Comma-separated tickers (US+EU)",
    )
    parser.add_argument("--start", type=str, default="2020-01-01")
    parser.add_argument("--end", type=str, default=None)
    args = parser.parse_args()

    symbols = [s.strip() for s in args.symbols.split(",") if s.strip()]
    df = collect_prices(symbols, args.start, args.end)

    os.makedirs("data/raw", exist_ok=True)
    df.to_csv("data/raw/market_data.csv", index=False)
    print(f"Saved market data for {len(symbols)} symbols to data/raw/market_data.csv")


if __name__ == "__main__":
    main()
