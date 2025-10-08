#!/usr/bin/env python3
"""
Generate Comprehensive Figures for Climate-Market Efficiency Research
==================================================================

This script generates publication-ready figures for both USA and EU regions
covering the full 2000-2025 period. It creates:
- Event counts by type for USA and EU
- Severity score distributions for USA and EU
- Event timelines for USA and EU
- Average event-window cumulative returns (CAR) for different symbols
- Regional comparison figures

Inputs:
- data/raw/all_storm_events.csv (contains both US and EU data)
- data/raw/market_data.csv (contains US and EU market data)
- data/raw/eu_storm_events.csv (EU-specific events)

Outputs:
- reports/figures/*.png
- paper/figures/*.png

Date: January 2025
"""

import os
import warnings
from datetime import datetime
from typing import Dict, List, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

warnings.filterwarnings("ignore")

# Set style
plt.style.use("seaborn-v0_8-whitegrid")
sns.set_palette("husl")

FIG_DIRS = [
    "reports/figures",
    "paper/figures",
]

# Data paths
STORM_EVENTS_PATH = "data/raw/all_storm_events.csv"
EU_STORM_EVENTS_PATH = "data/raw/eu_storm_events.csv"
MARKET_PATH = "data/raw/market_data.csv"

# Analysis parameters
PRIMARY_SYMBOLS = ["SPY", "XLE", "QQQ", "EZU", "VGK"]
EVENT_WINDOW = (-5, 5)
START_DATE = "2000-01-01"
END_DATE = "2025-12-31"


def ensure_dirs(dirs: List[str]) -> None:
    """Ensure output directories exist."""
    for d in dirs:
        os.makedirs(d, exist_ok=True)


def load_and_prepare_data() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load and prepare storm events and market data."""
    print("Loading data...")

    # Load storm events
    storm_events = pd.read_csv(STORM_EVENTS_PATH)
    storm_events["date"] = pd.to_datetime(storm_events["date"])

    # Load EU storm events
    eu_storm_events = pd.read_csv(EU_STORM_EVENTS_PATH)
    eu_storm_events["date"] = pd.to_datetime(eu_storm_events["date"])

    # Load market data
    market_data = pd.read_csv(MARKET_PATH)
    market_data["date"] = pd.to_datetime(market_data["date"])

    # Filter to date range
    storm_events = storm_events[
        (storm_events["date"] >= START_DATE) & (storm_events["date"] <= END_DATE)
    ].copy()

    eu_storm_events = eu_storm_events[
        (eu_storm_events["date"] >= START_DATE) & (eu_storm_events["date"] <= END_DATE)
    ].copy()

    market_data = market_data[
        (market_data["date"] >= START_DATE) & (market_data["date"] <= END_DATE)
    ].copy()

    # Clean market data - remove rows with NaN symbols
    market_data = market_data.dropna(subset=["symbol"])

    # Compute returns if not present
    if "returns" not in market_data.columns:
        market_data = market_data.sort_values(["symbol", "date"])
        market_data["returns"] = market_data.groupby("symbol")["close"].pct_change()

    print(f"Loaded {len(storm_events)} storm events")
    print(f"Loaded {len(eu_storm_events)} EU storm events")
    print(f"Loaded {len(market_data)} market data records")

    return storm_events, eu_storm_events, market_data


def plot_and_save(fig, name: str) -> None:
    """Save figure to all output directories."""
    for d in FIG_DIRS:
        path = os.path.join(d, name)
        fig.savefig(path, bbox_inches="tight", dpi=300, facecolor="white")
    plt.close(fig)


def plot_event_counts_by_type_and_region(
    storm_events: pd.DataFrame, eu_storm_events: pd.DataFrame
) -> None:
    """Plot event counts by type for both US and EU."""

    # Prepare US data
    us_events = storm_events[storm_events["region"] == "US"]
    us_counts = us_events["event_type"].value_counts().head(10)

    # Prepare EU data
    eu_counts = eu_storm_events["event_type"].value_counts().head(10)

    # Create subplot
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))

    # US events
    sns.barplot(x=us_counts.values, y=us_counts.index, ax=ax1, color="#1f77b4")
    ax1.set_title(
        "Event Counts by Type - USA (2000-2025)", fontsize=14, fontweight="bold"
    )
    ax1.set_xlabel("Number of Events", fontsize=12)
    ax1.set_ylabel("Event Type", fontsize=12)
    ax1.tick_params(axis="y", labelsize=10)

    # EU events
    sns.barplot(x=eu_counts.values, y=eu_counts.index, ax=ax2, color="#ff7f0e")
    ax2.set_title(
        "Event Counts by Type - EU (2000-2025)", fontsize=14, fontweight="bold"
    )
    ax2.set_xlabel("Number of Events", fontsize=12)
    ax2.set_ylabel("Event Type", fontsize=12)
    ax2.tick_params(axis="y", labelsize=10)

    plt.tight_layout()
    plot_and_save(fig, "event_counts_by_type_regional_comparison.png")


def plot_severity_distribution_by_region(
    storm_events: pd.DataFrame, eu_storm_events: pd.DataFrame
) -> None:
    """Plot severity score distributions for both regions."""

    # Prepare data
    us_events = storm_events[storm_events["region"] == "US"]
    us_severity = us_events["severity_score"].dropna()
    eu_severity = eu_storm_events["severity_score"].dropna()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

    # US severity distribution
    sns.histplot(us_severity, bins=50, kde=True, ax=ax1, color="#1f77b4", alpha=0.7)
    ax1.set_title(
        "Severity Score Distribution - USA (2000-2025)", fontsize=14, fontweight="bold"
    )
    ax1.set_xlabel("Severity Score", fontsize=12)
    ax1.set_ylabel("Frequency", fontsize=12)
    ax1.axvline(
        us_severity.mean(),
        color="red",
        linestyle="--",
        label=f"Mean: {us_severity.mean():.2f}",
    )
    ax1.legend()

    # EU severity distribution
    sns.histplot(eu_severity, bins=50, kde=True, ax=ax2, color="#ff7f0e", alpha=0.7)
    ax2.set_title(
        "Severity Score Distribution - EU (2000-2025)", fontsize=14, fontweight="bold"
    )
    ax2.set_xlabel("Severity Score", fontsize=12)
    ax2.set_ylabel("Frequency", fontsize=12)
    ax2.axvline(
        eu_severity.mean(),
        color="red",
        linestyle="--",
        label=f"Mean: {eu_severity.mean():.2f}",
    )
    ax2.legend()

    plt.tight_layout()
    plot_and_save(fig, "severity_distribution_regional_comparison.png")


def plot_event_timeline_by_region(
    storm_events: pd.DataFrame, eu_storm_events: pd.DataFrame
) -> None:
    """Plot event timelines for both regions."""

    # Prepare US data
    us_events = storm_events[storm_events["region"] == "US"]
    us_monthly = (
        us_events.groupby(us_events["date"].dt.to_period("M"))
        .size()
        .reset_index(name="count")
    )
    us_monthly["date"] = us_monthly["date"].dt.to_timestamp()

    # Prepare EU data
    eu_monthly = (
        eu_storm_events.groupby(eu_storm_events["date"].dt.to_period("M"))
        .size()
        .reset_index(name="count")
    )
    eu_monthly["date"] = eu_monthly["date"].dt.to_timestamp()

    fig, ax = plt.subplots(figsize=(16, 8))

    # Plot both regions
    ax.plot(
        us_monthly["date"],
        us_monthly["count"],
        label="USA",
        color="#1f77b4",
        linewidth=2,
        alpha=0.8,
    )
    ax.plot(
        eu_monthly["date"],
        eu_monthly["count"],
        label="EU",
        color="#ff7f0e",
        linewidth=2,
        alpha=0.8,
    )

    ax.set_title(
        "Event Timeline Comparison - USA vs EU (2000-2025)",
        fontsize=16,
        fontweight="bold",
    )
    ax.set_xlabel("Date", fontsize=12)
    ax.set_ylabel("Events per Month", fontsize=12)
    ax.legend(fontsize=12)
    ax.grid(True, alpha=0.3)

    # Add some styling
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()
    plot_and_save(fig, "event_timeline_regional_comparison.png")


def extract_event_window_returns(
    market_data: pd.DataFrame,
    events: pd.DataFrame,
    symbol: str,
    window: Tuple[int, int] = EVENT_WINDOW,
) -> pd.DataFrame:
    """Extract event window returns for a given symbol."""
    sym_df = market_data[market_data["symbol"] == symbol].copy()
    if sym_df.empty:
        return pd.DataFrame()

    sym_df = sym_df.sort_values("date").set_index("date")

    all_series = []
    for dt in events["date"].dropna().unique():
        dates = pd.date_range(
            dt + pd.Timedelta(days=window[0]),
            dt + pd.Timedelta(days=window[1]),
            freq="D",
        )
        sub = sym_df.reindex(dates)[["returns"]].rename(columns={"returns": "ret"})
        sub["relative_day"] = np.arange(window[0], window[1] + 1)
        sub["event_date"] = pd.Timestamp(dt)
        all_series.append(sub.reset_index(drop=True))

    if not all_series:
        return pd.DataFrame(columns=["relative_day", "ret", "event_date"])

    out = pd.concat(all_series, axis=0, ignore_index=True)
    return out.dropna(subset=["ret"])


def plot_average_car_by_region(
    market_data: pd.DataFrame,
    storm_events: pd.DataFrame,
    eu_storm_events: pd.DataFrame,
    symbol: str,
) -> None:
    """Plot average CAR for a symbol across both regions."""

    # Get US events
    us_events = storm_events[storm_events["region"] == "US"]

    # Extract returns for both regions
    us_ew = extract_event_window_returns(market_data, us_events, symbol)
    eu_ew = extract_event_window_returns(market_data, eu_storm_events, symbol)

    fig, ax = plt.subplots(figsize=(12, 6))

    # Plot US CAR
    if not us_ew.empty:
        us_mean_ret = us_ew.groupby("relative_day")["ret"].mean().reset_index()
        us_mean_ret = us_mean_ret.sort_values("relative_day")
        us_mean_ret["car"] = us_mean_ret["ret"].cumsum()
        ax.plot(
            us_mean_ret["relative_day"],
            us_mean_ret["car"],
            marker="o",
            label=f"USA (n={len(us_events)})",
            color="#1f77b4",
            linewidth=2,
            markersize=6,
        )

    # Plot EU CAR
    if not eu_ew.empty:
        eu_mean_ret = eu_ew.groupby("relative_day")["ret"].mean().reset_index()
        eu_mean_ret = eu_mean_ret.sort_values("relative_day")
        eu_mean_ret["car"] = eu_mean_ret["ret"].cumsum()
        ax.plot(
            eu_mean_ret["relative_day"],
            eu_mean_ret["car"],
            marker="s",
            label=f"EU (n={len(eu_storm_events)})",
            color="#ff7f0e",
            linewidth=2,
            markersize=6,
        )

    # Add reference lines
    ax.axvline(0, color="black", lw=1, ls="--", alpha=0.7)
    ax.axhline(0, color="gray", lw=1, ls=":", alpha=0.7)

    ax.set_title(
        f"Average Event-Window CAR for {symbol} - Regional Comparison (2000-2025)",
        fontsize=14,
        fontweight="bold",
    )
    ax.set_xlabel("Relative Day", fontsize=12)
    ax.set_ylabel("Cumulative Average Return", fontsize=12)
    ax.legend(fontsize=12)
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plot_and_save(fig, f"avg_car_{symbol.lower()}_regional_comparison.png")


def plot_regional_event_summary(
    storm_events: pd.DataFrame, eu_storm_events: pd.DataFrame
) -> None:
    """Create a comprehensive regional summary plot."""

    # Prepare data
    us_events = storm_events[storm_events["region"] == "US"]

    # Annual counts
    us_annual = us_events.groupby(us_events["date"].dt.year).size()
    eu_annual = eu_storm_events.groupby(eu_storm_events["date"].dt.year).size()

    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))

    # Annual event counts
    years = range(2000, 2026)
    us_counts = [us_annual.get(year, 0) for year in years]
    eu_counts = [eu_annual.get(year, 0) for year in years]

    ax1.plot(years, us_counts, label="USA", color="#1f77b4", linewidth=2, marker="o")
    ax1.plot(years, eu_counts, label="EU", color="#ff7f0e", linewidth=2, marker="s")
    ax1.set_title("Annual Event Counts by Region", fontsize=14, fontweight="bold")
    ax1.set_xlabel("Year", fontsize=12)
    ax1.set_ylabel("Number of Events", fontsize=12)
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # Event type comparison (top 5)
    us_top5 = us_events["event_type"].value_counts().head(5)
    eu_top5 = eu_storm_events["event_type"].value_counts().head(5)

    x = np.arange(len(us_top5))
    width = 0.35

    ax2.bar(
        x - width / 2, us_top5.values, width, label="USA", color="#1f77b4", alpha=0.8
    )
    ax2.bar(
        x + width / 2, eu_top5.values, width, label="EU", color="#ff7f0e", alpha=0.8
    )
    ax2.set_title("Top 5 Event Types Comparison", fontsize=14, fontweight="bold")
    ax2.set_xlabel("Event Type", fontsize=12)
    ax2.set_ylabel("Count", fontsize=12)
    ax2.set_xticks(x)
    ax2.set_xticklabels(us_top5.index, rotation=45, ha="right")
    ax2.legend()

    # Severity comparison
    us_severity = us_events["severity_score"].dropna()
    eu_severity = eu_storm_events["severity_score"].dropna()

    ax3.hist(
        us_severity, bins=30, alpha=0.7, label="USA", color="#1f77b4", density=True
    )
    ax3.hist(eu_severity, bins=30, alpha=0.7, label="EU", color="#ff7f0e", density=True)
    ax3.set_title(
        "Severity Score Distribution Comparison", fontsize=14, fontweight="bold"
    )
    ax3.set_xlabel("Severity Score", fontsize=12)
    ax3.set_ylabel("Density", fontsize=12)
    ax3.legend()

    # Monthly patterns
    us_monthly = us_events.groupby(us_events["date"].dt.month).size()
    eu_monthly = eu_storm_events.groupby(eu_storm_events["date"].dt.month).size()

    months = range(1, 13)
    us_monthly_counts = [us_monthly.get(month, 0) for month in months]
    eu_monthly_counts = [eu_monthly.get(month, 0) for month in months]

    ax4.plot(
        months, us_monthly_counts, label="USA", color="#1f77b4", linewidth=2, marker="o"
    )
    ax4.plot(
        months, eu_monthly_counts, label="EU", color="#ff7f0e", linewidth=2, marker="s"
    )
    ax4.set_title("Monthly Event Patterns", fontsize=14, fontweight="bold")
    ax4.set_xlabel("Month", fontsize=12)
    ax4.set_ylabel("Average Events", fontsize=12)
    ax4.set_xticks(months)
    ax4.set_xticklabels(
        [
            "Jan",
            "Feb",
            "Mar",
            "Apr",
            "May",
            "Jun",
            "Jul",
            "Aug",
            "Sep",
            "Oct",
            "Nov",
            "Dec",
        ]
    )
    ax4.legend()
    ax4.grid(True, alpha=0.3)

    plt.tight_layout()
    plot_and_save(fig, "regional_event_summary.png")


def main() -> None:
    """Main function to generate all figures."""
    print("Generating comprehensive figures for 2000-2025...")
    print("=" * 60)

    ensure_dirs(FIG_DIRS)

    # Load data
    storm_events, eu_storm_events, market_data = load_and_prepare_data()

    print("\nGenerating regional comparison figures...")

    # Generate regional comparison figures
    plot_event_counts_by_type_and_region(storm_events, eu_storm_events)
    plot_severity_distribution_by_region(storm_events, eu_storm_events)
    plot_event_timeline_by_region(storm_events, eu_storm_events)
    plot_regional_event_summary(storm_events, eu_storm_events)

    print("\nGenerating CAR analysis figures...")

    # Generate CAR figures for each symbol
    for symbol in PRIMARY_SYMBOLS:
        try:
            plot_average_car_by_region(
                market_data, storm_events, eu_storm_events, symbol
            )
            print(f"Generated CAR figure for {symbol}")
        except Exception as e:
            print(f"Warning: Could not generate CAR figure for {symbol}: {e}")

    print("\n" + "=" * 60)
    print("Figure generation completed!")
    print("Figures saved to:")
    for d in FIG_DIRS:
        print(f" - {d}")

    # List generated files
    print("\nGenerated files:")
    for d in FIG_DIRS:
        files = [f for f in os.listdir(d) if f.endswith(".png")]
        for f in sorted(files):
            print(f"  - {d}/{f}")


if __name__ == "__main__":
    main()
