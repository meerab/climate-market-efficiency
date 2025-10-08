#!/usr/bin/env python3
"""
Integrate Global Market Data
============================

This script integrates Asian market data with existing US and EU market data
to create a comprehensive global market dataset for the event study analysis.

Author: Research Assistant
Date: January 2025
"""

from datetime import datetime

import numpy as np
import pandas as pd


def load_existing_market_data():
    """Load existing US and EU market data."""
    print("=== LOADING EXISTING MARKET DATA ===")

    # Load existing market data
    market_data = pd.read_csv("data/raw/market_data.csv")
    print(f"Existing market data: {len(market_data)} records")
    print(f"Columns: {market_data.columns.tolist()}")

    # The existing data has a different structure - let's process it properly
    # It seems to have multiple close columns for different symbols
    print("Sample data:")
    print(market_data.head())

    return market_data


def load_asian_market_data():
    """Load Asian market data."""
    print("\n=== LOADING ASIAN MARKET DATA ===")

    asia_market = pd.read_csv("data/processed/asia_market_data.csv")
    print(f"Asian market data: {len(asia_market)} records")
    print(f"Countries: {asia_market['country'].unique()}")
    print(f"Symbols: {asia_market['symbol'].unique()}")

    return asia_market


def integrate_global_markets(us_eu_data, asia_data):
    """Integrate all market data into a unified format."""
    print("\n=== INTEGRATING GLOBAL MARKETS ===")

    # Prepare US/EU data
    us_eu_clean = us_eu_data.copy()
    us_eu_clean["Date"] = pd.to_datetime(us_eu_clean["date"])
    us_eu_clean["region"] = us_eu_clean["symbol"].map(
        {"XLE": "USA", "SPY": "USA", "QQQ": "USA", "EZU": "EU", "VGK": "EU"}
    )
    us_eu_clean["country"] = us_eu_clean["symbol"].map(
        {"XLE": "USA", "SPY": "USA", "QQQ": "USA", "EZU": "Europe", "VGK": "Europe"}
    )

    # Prepare Asian data
    asia_clean = asia_data.copy()
    asia_clean["Date"] = pd.to_datetime(asia_clean["Date"])

    # Standardize column names
    us_eu_clean = us_eu_clean.rename(
        columns={"date": "Date", "close": "Close", "returns": "returns"}
    )

    # Select common columns
    common_cols = ["Date", "Close", "returns", "symbol", "country", "region"]

    us_eu_final = us_eu_clean[common_cols].copy()
    asia_final = asia_clean[common_cols].copy()

    # Combine all data
    global_markets = pd.concat([us_eu_final, asia_final], ignore_index=True)

    print(f"Combined global markets: {len(global_markets)} records")
    print(f"Regions: {global_markets['region'].unique()}")
    print(f"Countries: {global_markets['country'].unique()}")
    print(f"Symbols: {global_markets['symbol'].unique()}")

    return global_markets


def create_market_summary(global_markets):
    """Create comprehensive market summary."""
    print("\n=== CREATING MARKET SUMMARY ===")

    summary = {
        "total_records": len(global_markets),
        "date_range": f"{global_markets['Date'].min()} to {global_markets['Date'].max()}",
        "regions": {
            "USA": len(global_markets[global_markets["region"] == "USA"]),
            "EU": len(global_markets[global_markets["region"] == "EU"]),
            "Asia": len(global_markets[global_markets["region"] == "Asia"]),
        },
        "countries": global_markets["country"].value_counts().to_dict(),
        "symbols": global_markets["symbol"].value_counts().to_dict(),
        "market_coverage": {
            "USA": global_markets[global_markets["region"] == "USA"][
                "symbol"
            ].nunique(),
            "EU": global_markets[global_markets["region"] == "EU"]["symbol"].nunique(),
            "Asia": global_markets[global_markets["region"] == "Asia"][
                "symbol"
            ].nunique(),
        },
    }

    print("Global Market Summary:")
    print(f"  Total Records: {summary['total_records']:,}")
    print(f"  Date Range: {summary['date_range']}")
    print(
        f"  USA Records: {summary['regions']['USA']:,} ({summary['market_coverage']['USA']} symbols)"
    )
    print(
        f"  EU Records: {summary['regions']['EU']:,} ({summary['market_coverage']['EU']} symbols)"
    )
    print(
        f"  Asia Records: {summary['regions']['Asia']:,} ({summary['market_coverage']['Asia']} symbols)"
    )

    return summary


def update_documentation(global_markets, summary):
    """Update documentation with global market coverage."""
    print("\n=== UPDATING DOCUMENTATION ===")

    # Update README
    readme_updates = f"""
## Global Market Coverage

Our analysis now includes comprehensive market data across three major regions:

### Market Data Summary
- **Total Records**: {summary['total_records']:,}
- **Date Range**: {summary['date_range']}
- **USA Markets**: {summary['market_coverage']['USA']} symbols ({summary['regions']['USA']:,} records)
- **EU Markets**: {summary['market_coverage']['EU']} symbols ({summary['regions']['EU']:,} records)  
- **Asian Markets**: {summary['market_coverage']['Asia']} symbols ({summary['regions']['Asia']:,} records)

### Market Symbols by Region

**USA Markets:**
- XLE (Energy Select Sector SPDR Fund)
- SPY (SPDR S&P 500 ETF Trust)
- QQQ (Invesco QQQ Trust)

**EU Markets:**
- EZU (iShares MSCI Eurozone ETF)
- VGK (Vanguard FTSE Europe ETF)

**Asian Markets:**
- Japan: ^N225 (Nikkei 225), ^TPX (TOPIX)
- China: 000001.SS (Shanghai Composite), 399001.SZ (Shenzhen Component)
- South Korea: ^KS11 (KOSPI)
- India: ^NSEI (NIFTY 50), ^BSESN (SENSEX)
- Singapore: ^STI (Straits Times Index)
- Hong Kong: ^HSI (Hang Seng Index)
- Taiwan: ^TWII (Taiwan Weighted)
- Australia: ^AXJO (ASX 200)
"""

    print("✓ Documentation updates prepared")
    return readme_updates


def main():
    """Main function to integrate global markets."""
    print("Global Market Integration")
    print("=" * 40)

    # Load existing data
    us_eu_data = load_existing_market_data()
    asia_data = load_asian_market_data()

    # Integrate markets
    global_markets = integrate_global_markets(us_eu_data, asia_data)

    # Create summary
    summary = create_market_summary(global_markets)

    # Save integrated data
    global_markets.to_csv("data/processed/global_market_data.csv", index=False)
    print("✓ Saved global market data")

    # Save summary
    import json

    with open("data/processed/global_market_summary.json", "w") as f:
        json.dump(summary, f, indent=2, default=str)
    print("✓ Saved market summary")

    # Update documentation
    doc_updates = update_documentation(global_markets, summary)

    print("\n" + "=" * 40)
    print("Global Market Integration Complete!")
    print(f"Total Records: {summary['total_records']:,}")
    print(f"USA: {summary['market_coverage']['USA']} symbols")
    print(f"EU: {summary['market_coverage']['EU']} symbols")
    print(f"Asia: {summary['market_coverage']['Asia']} symbols")
    print("\nGlobal market data saved to: data/processed/global_market_data.csv")


if __name__ == "__main__":
    main()
