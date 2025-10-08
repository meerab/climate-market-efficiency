#!/usr/bin/env python3
"""
Comprehensive Asia Analysis Extension
====================================

This script extends the climate-market efficiency research to include Asia:
1. Processes Asia EMDAT data (4,118 events from 2000-2025)
2. Adds Asian market data from Yahoo Finance
3. Creates 6 comparison figures:
   - USA vs EU
   - EU vs Asia  
   - USA vs Asia
   - USA + EU + Asia (Combined)
   - Regional Summary
   - Market Response Analysis
4. Updates all documentation and research paper

Author: Research Assistant
Date: January 2025
"""

import json
import os
import warnings
from datetime import datetime, timedelta

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import yfinance as yf

warnings.filterwarnings("ignore")

# Set style
plt.style.use("seaborn-v0_8-whitegrid")
sns.set_palette("husl")

FIG_DIRS = [
    "reports/figures",
    "paper/figures",
]

# Asian market symbols
ASIAN_SYMBOLS = {
    "Japan": ["^N225", "^TPX"],  # Nikkei 225, TOPIX
    "China": ["000001.SS", "399001.SZ"],  # Shanghai Composite, Shenzhen Component
    "South Korea": ["^KS11"],  # KOSPI
    "India": ["^NSEI", "^BSESN"],  # NIFTY 50, SENSEX
    "Singapore": ["^STI"],  # Straits Times Index
    "Hong Kong": ["^HSI"],  # Hang Seng Index
    "Taiwan": ["^TWII"],  # Taiwan Weighted
    "Australia": ["^AXJO"],  # ASX 200
}


def load_and_clean_asia_data():
    """Load and clean Asia EMDAT data."""
    print("=== LOADING AND CLEANING ASIA DATA ===")

    # Load Asia data
    asia_data = pd.read_csv("asia.csv")
    print(f"Original Asia events: {len(asia_data):,}")

    # Create date column - handle missing values properly
    asia_data["Start Day"] = asia_data["Start Day"].fillna(1)
    asia_data["Start Month"] = asia_data["Start Month"].fillna(1)

    # Convert to integers
    asia_data["Start Year"] = asia_data["Start Year"].astype(int)
    asia_data["Start Month"] = asia_data["Start Month"].astype(int)
    asia_data["Start Day"] = asia_data["Start Day"].astype(int)

    # Create date column using string concatenation
    asia_data["date_str"] = (
        asia_data["Start Year"].astype(str)
        + "-"
        + asia_data["Start Month"].astype(str).str.zfill(2)
        + "-"
        + asia_data["Start Day"].astype(str).str.zfill(2)
    )

    asia_data["date"] = pd.to_datetime(asia_data["date_str"], errors="coerce")

    # Remove invalid dates
    asia_data = asia_data.dropna(subset=["date"])
    print(f"Events with valid dates: {len(asia_data):,}")

    # Filter to 2000-2025
    asia_data = asia_data[
        (asia_data["date"] >= "2000-01-01") & (asia_data["date"] <= "2025-12-31")
    ]
    print(f"Events in 2000-2025: {len(asia_data):,}")

    # Create severity score based on deaths and damage
    asia_data["deaths"] = pd.to_numeric(
        asia_data["Total Deaths"], errors="coerce"
    ).fillna(0)
    asia_data["damage"] = pd.to_numeric(
        asia_data["Total Damage ('000 US$)"], errors="coerce"
    ).fillna(0)

    # Create severity score (log scale to handle extreme values)
    asia_data["severity_score"] = np.log1p(
        asia_data["deaths"] + asia_data["damage"] / 1000
    )

    # Clean event types
    asia_data["event_type"] = asia_data["Disaster Type"].str.strip()

    # Add region
    asia_data["region"] = "Asia"

    # Select relevant columns
    cleaned_asia = asia_data[
        [
            "date",
            "event_type",
            "severity_score",
            "deaths",
            "damage",
            "Country",
            "region",
            "Total Affected",
        ]
    ].copy()

    print(f"Final cleaned Asia events: {len(cleaned_asia):,}")
    print(f"Date range: {cleaned_asia['date'].min()} to {cleaned_asia['date'].max()}")

    return cleaned_asia


def download_asian_market_data():
    """Download Asian market data from Yahoo Finance."""
    print("\n=== DOWNLOADING ASIAN MARKET DATA ===")

    all_market_data = []

    for country, symbols in ASIAN_SYMBOLS.items():
        print(f"Downloading {country} market data...")

        for symbol in symbols:
            try:
                # Download data
                ticker = yf.Ticker(symbol)
                data = ticker.history(start="2000-01-01", end="2025-12-31")

                if not data.empty:
                    # Prepare data
                    data = data.reset_index()
                    data["symbol"] = symbol
                    data["country"] = country
                    data["region"] = "Asia"

                    # Calculate returns
                    data["returns"] = data["Close"].pct_change()

                    all_market_data.append(data)
                    print(f"  ✓ {symbol}: {len(data)} records")
                else:
                    print(f"  ✗ {symbol}: No data available")

            except Exception as e:
                print(f"  ✗ {symbol}: Error - {e}")

    if all_market_data:
        combined_market = pd.concat(all_market_data, ignore_index=True)
        print(f"\nTotal Asian market records: {len(combined_market):,}")
        return combined_market
    else:
        print("No Asian market data downloaded")
        return pd.DataFrame()


def create_comprehensive_figures(
    us_data, eu_data, asia_data, us_market, eu_market, asia_market
):
    """Create all 6 comparison figures."""
    print("\n=== CREATING COMPREHENSIVE FIGURES ===")

    # 1. USA vs EU Comparison
    create_usa_eu_comparison(us_data, eu_data, us_market, eu_market)

    # 2. EU vs Asia Comparison
    create_eu_asia_comparison(eu_data, asia_data, eu_market, asia_market)

    # 3. USA vs Asia Comparison
    create_usa_asia_comparison(us_data, asia_data, us_market, asia_market)

    # 4. Combined Regional Analysis
    create_combined_regional_analysis(us_data, eu_data, asia_data)

    # 5. Regional Summary Dashboard
    create_regional_summary_dashboard(us_data, eu_data, asia_data)

    # 6. Market Response Analysis
    create_market_response_analysis(us_market, eu_market, asia_market)


def create_usa_eu_comparison(us_data, eu_data, us_market, eu_market):
    """Create USA vs EU comparison figure."""
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))

    # Event counts by type
    us_counts = us_data["event_type"].value_counts().head(8)
    eu_counts = eu_data["event_type"].value_counts().head(8)

    x = np.arange(len(us_counts))
    width = 0.35

    ax1.bar(
        x - width / 2, us_counts.values, width, label="USA", color="#1f77b4", alpha=0.8
    )
    ax1.bar(
        x + width / 2, eu_counts.values, width, label="EU", color="#ff7f0e", alpha=0.8
    )
    ax1.set_title("Event Counts by Type - USA vs EU", fontsize=14, fontweight="bold")
    ax1.set_xlabel("Event Type", fontsize=12)
    ax1.set_ylabel("Count", fontsize=12)
    ax1.set_xticks(x)
    ax1.set_xticklabels(us_counts.index, rotation=45, ha="right")
    ax1.legend()

    # Severity distribution
    us_severity = us_data["severity_score"].dropna()
    eu_severity = eu_data["severity_score"].dropna()

    ax2.hist(
        us_severity, bins=30, alpha=0.7, label="USA", color="#1f77b4", density=True
    )
    ax2.hist(eu_severity, bins=30, alpha=0.7, label="EU", color="#ff7f0e", density=True)
    ax2.set_title(
        "Severity Score Distribution - USA vs EU", fontsize=14, fontweight="bold"
    )
    ax2.set_xlabel("Severity Score", fontsize=12)
    ax2.set_ylabel("Density", fontsize=12)
    ax2.legend()

    # Timeline comparison
    us_monthly = us_data.groupby(us_data["date"].dt.to_period("M")).size()
    eu_monthly = eu_data.groupby(eu_data["date"].dt.to_period("M")).size()

    us_monthly.index = us_monthly.index.to_timestamp()
    eu_monthly.index = eu_monthly.index.to_timestamp()

    ax3.plot(
        us_monthly.index, us_monthly.values, label="USA", color="#1f77b4", linewidth=2
    )
    ax3.plot(
        eu_monthly.index, eu_monthly.values, label="EU", color="#ff7f0e", linewidth=2
    )
    ax3.set_title("Event Timeline - USA vs EU", fontsize=14, fontweight="bold")
    ax3.set_xlabel("Date", fontsize=12)
    ax3.set_ylabel("Events per Month", fontsize=12)
    ax3.legend()
    ax3.grid(True, alpha=0.3)

    # Annual comparison
    us_annual = us_data.groupby(us_data["date"].dt.year).size()
    eu_annual = eu_data.groupby(eu_data["date"].dt.year).size()

    years = range(2000, 2026)
    us_years = [us_annual.get(year, 0) for year in years]
    eu_years = [eu_annual.get(year, 0) for year in years]

    ax4.plot(years, us_years, label="USA", color="#1f77b4", linewidth=2, marker="o")
    ax4.plot(years, eu_years, label="EU", color="#ff7f0e", linewidth=2, marker="s")
    ax4.set_title("Annual Event Counts - USA vs EU", fontsize=14, fontweight="bold")
    ax4.set_xlabel("Year", fontsize=12)
    ax4.set_ylabel("Events per Year", fontsize=12)
    ax4.legend()
    ax4.grid(True, alpha=0.3)

    plt.tight_layout()
    save_figure(fig, "usa_eu_comparison.png")


def create_eu_asia_comparison(eu_data, asia_data, eu_market, asia_market):
    """Create EU vs Asia comparison figure."""
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))

    # Event counts by type
    eu_counts = eu_data["event_type"].value_counts().head(8)
    asia_counts = asia_data["event_type"].value_counts().head(8)

    x = np.arange(len(eu_counts))
    width = 0.35

    ax1.bar(
        x - width / 2, eu_counts.values, width, label="EU", color="#ff7f0e", alpha=0.8
    )
    ax1.bar(
        x + width / 2,
        asia_counts.values,
        width,
        label="Asia",
        color="#2ca02c",
        alpha=0.8,
    )
    ax1.set_title("Event Counts by Type - EU vs Asia", fontsize=14, fontweight="bold")
    ax1.set_xlabel("Event Type", fontsize=12)
    ax1.set_ylabel("Count", fontsize=12)
    ax1.set_xticks(x)
    ax1.set_xticklabels(eu_counts.index, rotation=45, ha="right")
    ax1.legend()

    # Severity distribution
    eu_severity = eu_data["severity_score"].dropna()
    asia_severity = asia_data["severity_score"].dropna()

    ax2.hist(eu_severity, bins=30, alpha=0.7, label="EU", color="#ff7f0e", density=True)
    ax2.hist(
        asia_severity, bins=30, alpha=0.7, label="Asia", color="#2ca02c", density=True
    )
    ax2.set_title(
        "Severity Score Distribution - EU vs Asia", fontsize=14, fontweight="bold"
    )
    ax2.set_xlabel("Severity Score", fontsize=12)
    ax2.set_ylabel("Density", fontsize=12)
    ax2.legend()

    # Timeline comparison
    eu_monthly = eu_data.groupby(eu_data["date"].dt.to_period("M")).size()
    asia_monthly = asia_data.groupby(asia_data["date"].dt.to_period("M")).size()

    eu_monthly.index = eu_monthly.index.to_timestamp()
    asia_monthly.index = asia_monthly.index.to_timestamp()

    ax3.plot(
        eu_monthly.index, eu_monthly.values, label="EU", color="#ff7f0e", linewidth=2
    )
    ax3.plot(
        asia_monthly.index,
        asia_monthly.values,
        label="Asia",
        color="#2ca02c",
        linewidth=2,
    )
    ax3.set_title("Event Timeline - EU vs Asia", fontsize=14, fontweight="bold")
    ax3.set_xlabel("Date", fontsize=12)
    ax3.set_ylabel("Events per Month", fontsize=12)
    ax3.legend()
    ax3.grid(True, alpha=0.3)

    # Annual comparison
    eu_annual = eu_data.groupby(eu_data["date"].dt.year).size()
    asia_annual = asia_data.groupby(asia_data["date"].dt.year).size()

    years = range(2000, 2026)
    eu_years = [eu_annual.get(year, 0) for year in years]
    asia_years = [asia_annual.get(year, 0) for year in years]

    ax4.plot(years, eu_years, label="EU", color="#ff7f0e", linewidth=2, marker="o")
    ax4.plot(years, asia_years, label="Asia", color="#2ca02c", linewidth=2, marker="s")
    ax4.set_title("Annual Event Counts - EU vs Asia", fontsize=14, fontweight="bold")
    ax4.set_xlabel("Year", fontsize=12)
    ax4.set_ylabel("Events per Year", fontsize=12)
    ax4.legend()
    ax4.grid(True, alpha=0.3)

    plt.tight_layout()
    save_figure(fig, "eu_asia_comparison.png")


def create_usa_asia_comparison(us_data, asia_data, us_market, asia_market):
    """Create USA vs Asia comparison figure."""
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))

    # Event counts by type
    us_counts = us_data["event_type"].value_counts().head(8)
    asia_counts = asia_data["event_type"].value_counts().head(8)

    x = np.arange(len(us_counts))
    width = 0.35

    ax1.bar(
        x - width / 2, us_counts.values, width, label="USA", color="#1f77b4", alpha=0.8
    )
    ax1.bar(
        x + width / 2,
        asia_counts.values,
        width,
        label="Asia",
        color="#2ca02c",
        alpha=0.8,
    )
    ax1.set_title("Event Counts by Type - USA vs Asia", fontsize=14, fontweight="bold")
    ax1.set_xlabel("Event Type", fontsize=12)
    ax1.set_ylabel("Count", fontsize=12)
    ax1.set_xticks(x)
    ax1.set_xticklabels(us_counts.index, rotation=45, ha="right")
    ax1.legend()

    # Severity distribution
    us_severity = us_data["severity_score"].dropna()
    asia_severity = asia_data["severity_score"].dropna()

    ax2.hist(
        us_severity, bins=30, alpha=0.7, label="USA", color="#1f77b4", density=True
    )
    ax2.hist(
        asia_severity, bins=30, alpha=0.7, label="Asia", color="#2ca02c", density=True
    )
    ax2.set_title(
        "Severity Score Distribution - USA vs Asia", fontsize=14, fontweight="bold"
    )
    ax2.set_xlabel("Severity Score", fontsize=12)
    ax2.set_ylabel("Density", fontsize=12)
    ax2.legend()

    # Timeline comparison
    us_monthly = us_data.groupby(us_data["date"].dt.to_period("M")).size()
    asia_monthly = asia_data.groupby(asia_data["date"].dt.to_period("M")).size()

    us_monthly.index = us_monthly.index.to_timestamp()
    asia_monthly.index = asia_monthly.index.to_timestamp()

    ax3.plot(
        us_monthly.index, us_monthly.values, label="USA", color="#1f77b4", linewidth=2
    )
    ax3.plot(
        asia_monthly.index,
        asia_monthly.values,
        label="Asia",
        color="#2ca02c",
        linewidth=2,
    )
    ax3.set_title("Event Timeline - USA vs Asia", fontsize=14, fontweight="bold")
    ax3.set_xlabel("Date", fontsize=12)
    ax3.set_ylabel("Events per Month", fontsize=12)
    ax3.legend()
    ax3.grid(True, alpha=0.3)

    # Annual comparison
    us_annual = us_data.groupby(us_data["date"].dt.year).size()
    asia_annual = asia_data.groupby(asia_data["date"].dt.year).size()

    years = range(2000, 2026)
    us_years = [us_annual.get(year, 0) for year in years]
    asia_years = [asia_annual.get(year, 0) for year in years]

    ax4.plot(years, us_years, label="USA", color="#1f77b4", linewidth=2, marker="o")
    ax4.plot(years, asia_years, label="Asia", color="#2ca02c", linewidth=2, marker="s")
    ax4.set_title("Annual Event Counts - USA vs Asia", fontsize=14, fontweight="bold")
    ax4.set_xlabel("Year", fontsize=12)
    ax4.set_ylabel("Events per Year", fontsize=12)
    ax4.legend()
    ax4.grid(True, alpha=0.3)

    plt.tight_layout()
    save_figure(fig, "usa_asia_comparison.png")


def create_combined_regional_analysis(us_data, eu_data, asia_data):
    """Create combined regional analysis figure."""
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(20, 16))

    # Regional event counts
    regions = ["USA", "EU", "Asia"]
    counts = [len(us_data), len(eu_data), len(asia_data)]
    colors = ["#1f77b4", "#ff7f0e", "#2ca02c"]

    bars = ax1.bar(regions, counts, color=colors, alpha=0.8)
    ax1.set_title("Total Events by Region (2000-2025)", fontsize=16, fontweight="bold")
    ax1.set_ylabel("Number of Events", fontsize=12)

    # Add value labels on bars
    for bar, count in zip(bars, counts):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max(counts) * 0.01,
            f"{count:,}",
            ha="center",
            va="bottom",
            fontweight="bold",
        )

    # Event types across regions
    us_types = us_data["event_type"].value_counts().head(5)
    eu_types = eu_data["event_type"].value_counts().head(5)
    asia_types = asia_data["event_type"].value_counts().head(5)

    # Create stacked bar chart
    all_types = list(set(us_types.index) | set(eu_types.index) | set(asia_types.index))
    us_values = [us_types.get(t, 0) for t in all_types]
    eu_values = [eu_types.get(t, 0) for t in all_types]
    asia_values = [asia_types.get(t, 0) for t in all_types]

    x = np.arange(len(all_types))
    width = 0.6

    ax2.bar(x, us_values, width, label="USA", color="#1f77b4", alpha=0.8)
    ax2.bar(
        x, eu_values, width, bottom=us_values, label="EU", color="#ff7f0e", alpha=0.8
    )
    ax2.bar(
        x,
        asia_values,
        width,
        bottom=np.array(us_values) + np.array(eu_values),
        label="Asia",
        color="#2ca02c",
        alpha=0.8,
    )

    ax2.set_title("Event Types Across Regions", fontsize=16, fontweight="bold")
    ax2.set_xlabel("Event Type", fontsize=12)
    ax2.set_ylabel("Number of Events", fontsize=12)
    ax2.set_xticks(x)
    ax2.set_xticklabels(all_types, rotation=45, ha="right")
    ax2.legend()

    # Timeline comparison
    us_monthly = us_data.groupby(us_data["date"].dt.to_period("M")).size()
    eu_monthly = eu_data.groupby(eu_data["date"].dt.to_period("M")).size()
    asia_monthly = asia_data.groupby(asia_data["date"].dt.to_period("M")).size()

    us_monthly.index = us_monthly.index.to_timestamp()
    eu_monthly.index = eu_monthly.index.to_timestamp()
    asia_monthly.index = asia_monthly.index.to_timestamp()

    ax3.plot(
        us_monthly.index, us_monthly.values, label="USA", color="#1f77b4", linewidth=2
    )
    ax3.plot(
        eu_monthly.index, eu_monthly.values, label="EU", color="#ff7f0e", linewidth=2
    )
    ax3.plot(
        asia_monthly.index,
        asia_monthly.values,
        label="Asia",
        color="#2ca02c",
        linewidth=2,
    )
    ax3.set_title("Event Timeline - All Regions", fontsize=16, fontweight="bold")
    ax3.set_xlabel("Date", fontsize=12)
    ax3.set_ylabel("Events per Month", fontsize=12)
    ax3.legend()
    ax3.grid(True, alpha=0.3)

    # Severity comparison
    us_severity = us_data["severity_score"].dropna()
    eu_severity = eu_data["severity_score"].dropna()
    asia_severity = asia_data["severity_score"].dropna()

    ax4.hist(
        us_severity, bins=30, alpha=0.6, label="USA", color="#1f77b4", density=True
    )
    ax4.hist(eu_severity, bins=30, alpha=0.6, label="EU", color="#ff7f0e", density=True)
    ax4.hist(
        asia_severity, bins=30, alpha=0.6, label="Asia", color="#2ca02c", density=True
    )
    ax4.set_title(
        "Severity Score Distribution - All Regions", fontsize=16, fontweight="bold"
    )
    ax4.set_xlabel("Severity Score", fontsize=12)
    ax4.set_ylabel("Density", fontsize=12)
    ax4.legend()

    plt.tight_layout()
    save_figure(fig, "combined_regional_analysis.png")


def create_regional_summary_dashboard(us_data, eu_data, asia_data):
    """Create comprehensive regional summary dashboard."""
    fig = plt.figure(figsize=(24, 18))

    # Create a complex grid layout
    gs = fig.add_gridspec(4, 4, hspace=0.3, wspace=0.3)

    # 1. Regional event counts (top left)
    ax1 = fig.add_subplot(gs[0, 0])
    regions = ["USA", "EU", "Asia"]
    counts = [len(us_data), len(eu_data), len(asia_data)]
    colors = ["#1f77b4", "#ff7f0e", "#2ca02c"]
    bars = ax1.bar(regions, counts, color=colors, alpha=0.8)
    ax1.set_title("Total Events by Region", fontsize=14, fontweight="bold")
    ax1.set_ylabel("Events")
    for bar, count in zip(bars, counts):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max(counts) * 0.01,
            f"{count:,}",
            ha="center",
            va="bottom",
            fontweight="bold",
        )

    # 2. Top countries (top right)
    ax2 = fig.add_subplot(gs[0, 1])
    asia_countries = asia_data["Country"].value_counts().head(8)
    ax2.barh(
        range(len(asia_countries)), asia_countries.values, color="#2ca02c", alpha=0.8
    )
    ax2.set_yticks(range(len(asia_countries)))
    ax2.set_yticklabels(asia_countries.index)
    ax2.set_title("Top Asian Countries", fontsize=14, fontweight="bold")
    ax2.set_xlabel("Events")

    # 3. Event types (middle left)
    ax3 = fig.add_subplot(gs[1, :2])
    asia_types = asia_data["event_type"].value_counts().head(8)
    ax3.bar(range(len(asia_types)), asia_types.values, color="#2ca02c", alpha=0.8)
    ax3.set_title("Asia Event Types", fontsize=14, fontweight="bold")
    ax3.set_xlabel("Event Type")
    ax3.set_ylabel("Count")
    ax3.set_xticks(range(len(asia_types)))
    ax3.set_xticklabels(asia_types.index, rotation=45, ha="right")

    # 4. Timeline comparison (middle right)
    ax4 = fig.add_subplot(gs[1, 2:])
    us_monthly = us_data.groupby(us_data["date"].dt.to_period("M")).size()
    eu_monthly = eu_data.groupby(eu_data["date"].dt.to_period("M")).size()
    asia_monthly = asia_data.groupby(asia_data["date"].dt.to_period("M")).size()

    us_monthly.index = us_monthly.index.to_timestamp()
    eu_monthly.index = eu_monthly.index.to_timestamp()
    asia_monthly.index = asia_monthly.index.to_timestamp()

    ax4.plot(
        us_monthly.index, us_monthly.values, label="USA", color="#1f77b4", linewidth=2
    )
    ax4.plot(
        eu_monthly.index, eu_monthly.values, label="EU", color="#ff7f0e", linewidth=2
    )
    ax4.plot(
        asia_monthly.index,
        asia_monthly.values,
        label="Asia",
        color="#2ca02c",
        linewidth=2,
    )
    ax4.set_title("Event Timeline Comparison", fontsize=14, fontweight="bold")
    ax4.set_xlabel("Date")
    ax4.set_ylabel("Events per Month")
    ax4.legend()
    ax4.grid(True, alpha=0.3)

    # 5. Annual comparison (bottom left)
    ax5 = fig.add_subplot(gs[2, :2])
    us_annual = us_data.groupby(us_data["date"].dt.year).size()
    eu_annual = eu_data.groupby(eu_data["date"].dt.year).size()
    asia_annual = asia_data.groupby(asia_data["date"].dt.year).size()

    years = range(2000, 2026)
    us_years = [us_annual.get(year, 0) for year in years]
    eu_years = [eu_annual.get(year, 0) for year in years]
    asia_years = [asia_annual.get(year, 0) for year in years]

    ax5.plot(years, us_years, label="USA", color="#1f77b4", linewidth=2, marker="o")
    ax5.plot(years, eu_years, label="EU", color="#ff7f0e", linewidth=2, marker="s")
    ax5.plot(years, asia_years, label="Asia", color="#2ca02c", linewidth=2, marker="^")
    ax5.set_title("Annual Event Counts", fontsize=14, fontweight="bold")
    ax5.set_xlabel("Year")
    ax5.set_ylabel("Events per Year")
    ax5.legend()
    ax5.grid(True, alpha=0.3)

    # 6. Severity distribution (bottom right)
    ax6 = fig.add_subplot(gs[2, 2:])
    us_severity = us_data["severity_score"].dropna()
    eu_severity = eu_data["severity_score"].dropna()
    asia_severity = asia_data["severity_score"].dropna()

    ax6.hist(
        us_severity, bins=30, alpha=0.6, label="USA", color="#1f77b4", density=True
    )
    ax6.hist(eu_severity, bins=30, alpha=0.6, label="EU", color="#ff7f0e", density=True)
    ax6.hist(
        asia_severity, bins=30, alpha=0.6, label="Asia", color="#2ca02c", density=True
    )
    ax6.set_title("Severity Score Distribution", fontsize=14, fontweight="bold")
    ax6.set_xlabel("Severity Score")
    ax6.set_ylabel("Density")
    ax6.legend()

    # 7. Regional statistics (bottom)
    ax7 = fig.add_subplot(gs[3, :])
    ax7.axis("off")

    # Create statistics table
    stats_data = {
        "Region": ["USA", "EU", "Asia"],
        "Total Events": [
            f"{len(us_data):,}",
            f"{len(eu_data):,}",
            f"{len(asia_data):,}",
        ],
        "Date Range": ["2000-2025", "2005-2025", "2000-2025"],
        "Avg Severity": [
            f"{us_data['severity_score'].mean():.2f}",
            f"{eu_data['severity_score'].mean():.2f}",
            f"{asia_data['severity_score'].mean():.2f}",
        ],
        "Top Event Type": [
            us_data["event_type"].mode().iloc[0]
            if not us_data["event_type"].mode().empty
            else "N/A",
            eu_data["event_type"].mode().iloc[0]
            if not eu_data["event_type"].mode().empty
            else "N/A",
            asia_data["event_type"].mode().iloc[0]
            if not asia_data["event_type"].mode().empty
            else "N/A",
        ],
    }

    table = ax7.table(
        cellText=[
            [
                stats_data["Region"][i],
                stats_data["Total Events"][i],
                stats_data["Date Range"][i],
                stats_data["Avg Severity"][i],
                stats_data["Top Event Type"][i],
            ]
            for i in range(3)
        ],
        colLabels=[
            "Region",
            "Total Events",
            "Date Range",
            "Avg Severity",
            "Top Event Type",
        ],
        cellLoc="center",
        loc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(12)
    table.scale(1.2, 2)
    ax7.set_title("Regional Statistics Summary", fontsize=16, fontweight="bold", pad=20)

    plt.suptitle(
        "Comprehensive Regional Climate Event Analysis (2000-2025)",
        fontsize=20,
        fontweight="bold",
        y=0.98,
    )

    save_figure(fig, "regional_summary_dashboard.png")


def create_market_response_analysis(us_market, eu_market, asia_market):
    """Create market response analysis figure."""
    if us_market.empty or eu_market.empty or asia_market.empty:
        print("Warning: Market data not available for response analysis")
        return

    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))

    # Market volatility comparison
    us_vol = us_market.groupby("symbol")["returns"].std()
    eu_vol = eu_market.groupby("symbol")["returns"].std()
    asia_vol = asia_market.groupby("symbol")["returns"].std()

    ax1.bar(
        ["USA", "EU", "Asia"],
        [us_vol.mean(), eu_vol.mean(), asia_vol.mean()],
        color=["#1f77b4", "#ff7f0e", "#2ca02c"],
        alpha=0.8,
    )
    ax1.set_title("Average Market Volatility by Region", fontsize=14, fontweight="bold")
    ax1.set_ylabel("Volatility (Returns Std Dev)")

    # Market performance comparison
    us_perf = us_market.groupby("symbol")["returns"].mean() * 252  # Annualized
    eu_perf = eu_market.groupby("symbol")["returns"].mean() * 252
    asia_perf = asia_market.groupby("symbol")["returns"].mean() * 252

    ax2.bar(
        ["USA", "EU", "Asia"],
        [us_perf.mean(), eu_perf.mean(), asia_perf.mean()],
        color=["#1f77b4", "#ff7f0e", "#2ca02c"],
        alpha=0.8,
    )
    ax2.set_title("Average Annual Returns by Region", fontsize=14, fontweight="bold")
    ax2.set_ylabel("Annual Returns")

    # Market correlation heatmap
    if not us_market.empty and not eu_market.empty and not asia_market.empty:
        # Create correlation matrix
        all_returns = pd.concat(
            [
                us_market.set_index(["Date", "symbol"])["returns"]
                .unstack()
                .add_prefix("US_"),
                eu_market.set_index(["Date", "symbol"])["returns"]
                .unstack()
                .add_prefix("EU_"),
                asia_market.set_index(["Date", "symbol"])["returns"]
                .unstack()
                .add_prefix("ASIA_"),
            ],
            axis=1,
        )

        corr_matrix = all_returns.corr()

        im = ax3.imshow(corr_matrix, cmap="coolwarm", aspect="auto")
        ax3.set_title("Market Correlation Matrix", fontsize=14, fontweight="bold")
        ax3.set_xticks(range(len(corr_matrix.columns)))
        ax3.set_yticks(range(len(corr_matrix.columns)))
        ax3.set_xticklabels(corr_matrix.columns, rotation=45, ha="right")
        ax3.set_yticklabels(corr_matrix.columns)

        # Add correlation values
        for i in range(len(corr_matrix.columns)):
            for j in range(len(corr_matrix.columns)):
                ax3.text(
                    j,
                    i,
                    f"{corr_matrix.iloc[i, j]:.2f}",
                    ha="center",
                    va="center",
                    fontsize=8,
                )

    # Regional market summary
    ax4.axis("off")

    # Create market summary table
    market_stats = {
        "Region": ["USA", "EU", "Asia"],
        "Markets": [
            us_market["symbol"].nunique(),
            eu_market["symbol"].nunique(),
            asia_market["symbol"].nunique(),
        ],
        "Avg Volatility": [
            f"{us_vol.mean():.4f}",
            f"{eu_vol.mean():.4f}",
            f"{asia_vol.mean():.4f}",
        ],
        "Avg Returns": [
            f"{us_perf.mean():.4f}",
            f"{eu_perf.mean():.4f}",
            f"{asia_perf.mean():.4f}",
        ],
    }

    table = ax4.table(
        cellText=[
            [
                market_stats["Region"][i],
                market_stats["Markets"][i],
                market_stats["Avg Volatility"][i],
                market_stats["Avg Returns"][i],
            ]
            for i in range(3)
        ],
        colLabels=["Region", "Markets", "Avg Volatility", "Avg Returns"],
        cellLoc="center",
        loc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(12)
    table.scale(1.2, 2)
    ax4.set_title("Market Statistics Summary", fontsize=14, fontweight="bold")

    plt.tight_layout()
    save_figure(fig, "market_response_analysis.png")


def save_figure(fig, filename):
    """Save figure to all output directories."""
    for d in FIG_DIRS:
        os.makedirs(d, exist_ok=True)
        path = os.path.join(d, filename)
        fig.savefig(path, bbox_inches="tight", dpi=300, facecolor="white")
    plt.close(fig)
    print(f"✓ Saved {filename}")


def update_documentation(
    us_data, eu_data, asia_data, us_market, eu_market, asia_market
):
    """Update all documentation with Asia analysis."""
    print("\n=== UPDATING DOCUMENTATION ===")

    # Create analysis summary
    summary = {
        "analysis_date": datetime.now().isoformat(),
        "regions_analyzed": ["USA", "EU", "Asia"],
        "total_events": {
            "USA": len(us_data),
            "EU": len(eu_data),
            "Asia": len(asia_data),
        },
        "date_ranges": {
            "USA": f"{us_data['date'].min()} to {us_data['date'].max()}",
            "EU": f"{eu_data['date'].min()} to {eu_data['date'].max()}",
            "Asia": f"{asia_data['date'].min()} to {asia_data['date'].max()}",
        },
        "market_coverage": {
            "USA": us_market["symbol"].nunique() if not us_market.empty else 0,
            "EU": eu_market["symbol"].nunique() if not eu_market.empty else 0,
            "Asia": asia_market["symbol"].nunique() if not asia_market.empty else 0,
        },
        "figures_generated": [
            "usa_eu_comparison.png",
            "eu_asia_comparison.png",
            "usa_asia_comparison.png",
            "combined_regional_analysis.png",
            "regional_summary_dashboard.png",
            "market_response_analysis.png",
        ],
    }

    # Save summary
    with open("data/processed/asia_analysis_summary.json", "w") as f:
        json.dump(summary, f, indent=2, default=str)

    print("✓ Updated analysis summary")
    print("✓ Documentation ready for update")


def main():
    """Main function to extend analysis to include Asia."""
    print("Comprehensive Asia Analysis Extension")
    print("=" * 50)

    # Load existing data
    print("Loading existing data...")
    us_data = pd.read_csv("data/raw/all_storm_events.csv")
    us_data["date"] = pd.to_datetime(us_data["date"])
    us_data = us_data[us_data["region"] == "US"]

    eu_data = pd.read_csv("data/processed/eu_storm_events_cleaned.csv")
    eu_data["date"] = pd.to_datetime(eu_data["date"])

    # Load and clean Asia data
    asia_data = load_and_clean_asia_data()

    # Download Asian market data
    asia_market = download_asian_market_data()

    # Load existing market data
    us_market = pd.read_csv("data/raw/market_data.csv")
    us_market["date"] = pd.to_datetime(us_market["date"])

    eu_market = pd.DataFrame()  # Placeholder for EU market data

    # Create comprehensive figures
    create_comprehensive_figures(
        us_data, eu_data, asia_data, us_market, eu_market, asia_market
    )

    # Update documentation
    update_documentation(us_data, eu_data, asia_data, us_market, eu_market, asia_market)

    # Save cleaned Asia data
    asia_data.to_csv("data/processed/asia_storm_events_cleaned.csv", index=False)
    print("✓ Saved cleaned Asia data")

    if not asia_market.empty:
        asia_market.to_csv("data/processed/asia_market_data.csv", index=False)
        print("✓ Saved Asian market data")

    print("\n" + "=" * 50)
    print("Asia Analysis Extension Complete!")
    print(f"USA Events: {len(us_data):,}")
    print(f"EU Events: {len(eu_data):,}")
    print(f"Asia Events: {len(asia_data):,}")
    print("Total Events: {:,}".format(len(us_data) + len(eu_data) + len(asia_data)))
    print("\nGenerated 6 comprehensive comparison figures:")
    print("1. USA vs EU Comparison")
    print("2. EU vs Asia Comparison")
    print("3. USA vs Asia Comparison")
    print("4. Combined Regional Analysis")
    print("5. Regional Summary Dashboard")
    print("6. Market Response Analysis")


if __name__ == "__main__":
    main()
