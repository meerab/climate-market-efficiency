#!/usr/bin/env python3
"""
Generate Figures for Climate-Market Efficiency Research
======================================================

This script generates publication-ready figures used in the research paper and README.
It creates:
- Event counts by type (bar chart)
- Severity score distribution (histogram)
- Event timeline (events over time)
- Average event-window cumulative returns (CAR) for SPY and XLE

Inputs:
- data/raw/noaa_storm_events_aligned.csv
- data/raw/market_data.csv

Outputs:
- reports/figures/*.png
- paper/figures/*.png

Date: October 7, 2025
"""

import os
from typing import List, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

sns.set(style="whitegrid")

FIG_DIRS = [
    "reports/figures",
    "paper/figures",
]

EVENTS_PATH = "data/raw/noaa_storm_events_aligned.csv"
MARKET_PATH = "data/raw/market_data.csv"

PRIMARY_SYMBOLS = ["SPY", "XLE"]
EVENT_WINDOW = (-5, 5)


def ensure_dirs(dirs: List[str]) -> None:
    for d in dirs:
        os.makedirs(d, exist_ok=True)


def load_data() -> Tuple[pd.DataFrame, pd.DataFrame]:
    events = pd.read_csv(EVENTS_PATH)
    market = pd.read_csv(MARKET_PATH)

    # Normalize dates (timezone-naive)
    events["date"] = pd.to_datetime(
        events["date"]
    )  # aligned file should be naive already
    market["date"] = pd.to_datetime(market["date"], utc=True).dt.tz_localize(None)

    # Basic validations
    if "event_type" not in events.columns:
        raise ValueError("Expected column 'event_type' in storm events data.")
    if not set(["date", "symbol"]).issubset(set(market.columns)):
        raise ValueError("Expected columns 'date' and 'symbol' in market data.")

    return events, market


def compute_returns(market: pd.DataFrame) -> pd.DataFrame:
    """Ensure a 'returns' column exists per symbol based on 'close' if not present."""
    market = market.copy()
    # If returns already present, keep it. Else compute from close.
    if "returns" not in market.columns:
        if "close" not in market.columns:
            raise ValueError(
                "Market data missing 'returns' and 'close' columns; cannot compute returns."
            )
        market = market.sort_values(["symbol", "date"]).copy()
        market["returns"] = market.groupby("symbol")["close"].pct_change().astype(float)
    return market


def plot_and_save(fig, name: str) -> None:
    for d in FIG_DIRS:
        path = os.path.join(d, name)
        fig.savefig(path, bbox_inches="tight", dpi=200)
    plt.close(fig)


def plot_event_counts_by_type(events: pd.DataFrame) -> None:
    counts = events["event_type"].value_counts().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(x=counts.values, y=counts.index, ax=ax, color="#4C78A8")
    ax.set_title("Event Counts by Type (2020–2024)")
    ax.set_xlabel("Number of Events")
    ax.set_ylabel("Event Type")
    plot_and_save(fig, "event_counts_by_type.png")


def plot_severity_distribution(events: pd.DataFrame) -> None:
    if "severity_score" in events.columns:
        fig, ax = plt.subplots(figsize=(10, 6))
        sns.histplot(
            events["severity_score"].dropna(), bins=30, kde=True, ax=ax, color="#72B7B2"
        )
        ax.set_title("Severity Score Distribution")
        ax.set_xlabel("Severity Score")
        ax.set_ylabel("Frequency")
        plot_and_save(fig, "severity_score_distribution.png")


def plot_event_timeline(events: pd.DataFrame) -> None:
    daily_counts = (
        events.groupby(events["date"].dt.to_period("M"))
        .size()
        .reset_index(name="count")
    )
    daily_counts["date"] = daily_counts["date"].dt.to_timestamp()
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(daily_counts["date"], daily_counts["count"], color="#F58518", lw=2)
    ax.set_title("Event Timeline (Monthly Counts)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Events per Month")
    plot_and_save(fig, "event_timeline_monthly.png")


def extract_event_window_returns(
    market: pd.DataFrame,
    events: pd.DataFrame,
    symbol: str,
    window: Tuple[int, int] = EVENT_WINDOW,
) -> pd.DataFrame:
    """Compute event-window raw returns for a given symbol around each event date."""
    sym_df = market[market["symbol"] == symbol].copy()
    sym_df = sym_df.sort_values("date")

    # Build a fast datetime index mapping
    sym_df = sym_df.set_index("date")

    all_series = []
    for dt in events["date"].dropna().unique():
        # Construct window dates from dt-5 ... dt+5
        dates = pd.date_range(
            dt + pd.Timedelta(days=window[0]),
            dt + pd.Timedelta(days=window[1]),
            freq="D",
        )
        # Align to available trading days
        sub = sym_df.reindex(dates)[["returns"]].rename(columns={"returns": "ret"})
        sub["relative_day"] = np.arange(window[0], window[1] + 1)
        sub["event_date"] = pd.Timestamp(dt)
        all_series.append(sub.reset_index(drop=True))

    if not all_series:
        return pd.DataFrame(columns=["relative_day", "ret", "event_date"])

    out = pd.concat(all_series, axis=0, ignore_index=True)
    return out.dropna(subset=["ret"])  # drop missing trading days


def plot_average_car(market: pd.DataFrame, events: pd.DataFrame, symbol: str) -> None:
    ew = extract_event_window_returns(market, events, symbol)
    if ew.empty:
        return
    # Average across events
    mean_ret = ew.groupby("relative_day")["ret"].mean().reset_index()
    mean_ret = mean_ret.sort_values("relative_day")
    mean_ret["car"] = mean_ret["ret"].cumsum()

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(mean_ret["relative_day"], mean_ret["car"], marker="o", color="#54A24B")
    ax.axvline(0, color="black", lw=1, ls="--")
    ax.axhline(0, color="gray", lw=1, ls=":")
    ax.set_title(f"Average Event-Window CAR for {symbol} (Raw Returns)")
    ax.set_xlabel("Relative Day")
    ax.set_ylabel("Cumulative Average Return")
    plot_and_save(fig, f"avg_car_{symbol.lower()}.png")


def main() -> None:
    print("Generating figures...")
    ensure_dirs(FIG_DIRS)
    events, market = load_data()
    market = compute_returns(market)

    plot_event_counts_by_type(events)
    plot_severity_distribution(events)
    plot_event_timeline(events)

    for sym in PRIMARY_SYMBOLS:
        try:
            plot_average_car(market, events, sym)
        except Exception as e:
            print(f"Warning: could not plot CAR for {sym}: {e}")

    print("Figures saved to:")
    for d in FIG_DIRS:
        print(f" - {d}")


if __name__ == "__main__":
    main()
