"""
Data Loading Utilities for Climate Events Dashboard
=================================================

This module provides cached data loading functions for the dashboard,
including processed analysis results and real-time market data.
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

import pandas as pd
import streamlit as st
import yfinance as yf


@st.cache_data(ttl=3600)  # Cache for 1 hour
def load_market_summary() -> Dict:
    """Load comprehensive market summary data."""
    try:
        with open("data/processed/comprehensive_market_summary.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "total_symbols": 16,
            "us_symbols": ["XLE", "SPY", "QQQ"],
            "eu_symbols": ["EZU", "VGK"],
            "asian_symbols": [
                "^N225",
                "^TPX",
                "000001.SS",
                "399001.SZ",
                "^KS11",
                "^NSEI",
                "^BSESN",
                "^STI",
                "^HSI",
                "^TWII",
                "^AXJO",
            ],
        }


@st.cache_data(ttl=3600)
def load_enhanced_analysis() -> Dict:
    """Load enhanced analysis report."""
    try:
        with open("data/processed/enhanced_analysis_report.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"summary": {"total_events": 0}}


@st.cache_data(ttl=3600)
def load_asia_analysis() -> Dict:
    """Load Asia analysis summary."""
    try:
        with open("data/processed/asia_analysis_summary.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"regions_analyzed": ["USA", "EU", "Asia"]}


@st.cache_data(ttl=3600)
def load_event_study_results() -> pd.DataFrame:
    """Load event study results."""
    try:
        return pd.read_csv("data/processed/streamlined_results_summary.csv")
    except FileNotFoundError:
        return pd.DataFrame(
            {
                "symbol": ["XLE", "SPY", "QQQ"],
                "abnormal_return": [0.0, 0.0, 0.0],
                "t_statistic": [0.0, 0.0, 0.0],
                "p_value": [1.0, 1.0, 1.0],
            }
        )


@st.cache_data(ttl=300)  # Cache for 5 minutes
def load_market_data(symbols: List[str], period: str = "1mo") -> pd.DataFrame:
    """Load real-time market data for given symbols."""
    try:
        data = {}
        for symbol in symbols:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period=period)
            if not hist.empty:
                data[symbol] = hist["Close"]

        if data:
            df = pd.DataFrame(data)
            df.index.name = "Date"
            return df
        else:
            return pd.DataFrame()
    except Exception as e:
        st.error(f"Error loading market data: {str(e)}")
        return pd.DataFrame()


@st.cache_data(ttl=60)  # Cache for 1 minute
def get_current_prices(symbols: List[str]) -> Dict[str, Dict]:
    """Get current market prices and basic info."""
    current_data = {}

    for symbol in symbols:
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info

            current_data[symbol] = {
                "current_price": info.get("currentPrice", 0),
                "previous_close": info.get("previousClose", 0),
                "change": info.get("currentPrice", 0) - info.get("previousClose", 0),
                "change_percent": (
                    (info.get("currentPrice", 0) - info.get("previousClose", 0))
                    / info.get("previousClose", 1)
                )
                * 100,
                "volume": info.get("volume", 0),
                "market_cap": info.get("marketCap", 0),
                "name": info.get("longName", symbol),
            }
        except Exception as e:
            current_data[symbol] = {
                "current_price": 0,
                "previous_close": 0,
                "change": 0,
                "change_percent": 0,
                "volume": 0,
                "market_cap": 0,
                "name": symbol,
            }

    return current_data


@st.cache_data(ttl=3600)
def load_historical_market_data() -> Dict[str, pd.DataFrame]:
    """Load historical market data from processed files."""
    market_data = {}

    # Try to load different period files
    periods = [
        "full_period",
        "recent_period",
        "covid_period",
        "pre_covid",
        "post_covid",
    ]

    for period in periods:
        file_path = f"data/processed/market_data_{period}.csv"
        if os.path.exists(file_path):
            try:
                df = pd.read_csv(file_path, index_col=0, parse_dates=True)
                market_data[period] = df
            except Exception as e:
                continue

    return market_data


@st.cache_data(ttl=3600)
def load_storm_events_data() -> Dict[str, pd.DataFrame]:
    """Load storm events data from processed files."""
    storm_data = {}

    # Try to load different period files
    periods = [
        "full_period",
        "recent_period",
        "covid_period",
        "pre_covid",
        "post_covid",
    ]

    for period in periods:
        file_path = f"data/processed/storm_events_{period}.csv"
        if os.path.exists(file_path):
            try:
                df = pd.read_csv(file_path)
                if "date" in df.columns:
                    df["date"] = pd.to_datetime(df["date"])
                storm_data[period] = df
            except Exception as e:
                continue

    return storm_data


def get_available_figures() -> List[str]:
    """Get list of available figure files."""
    figures_dir = "figures"
    if os.path.exists(figures_dir):
        return [f for f in os.listdir(figures_dir) if f.endswith(".png")]
    return []


@st.cache_data(ttl=1800)  # Cache for 30 minutes
def load_regional_data() -> Dict:
    """Load regional analysis data."""
    regional_data = {
        "usa": {
            "events": 1554063,
            "period": "2000-2025",
            "markets": ["XLE", "SPY", "QQQ"],
            "description": "Comprehensive NOAA reporting of all weather events",
        },
        "eu": {
            "events": 438,
            "period": "2005-2025",
            "markets": ["EZU", "VGK"],
            "description": "Significant disasters after data quality improvements",
        },
        "asia": {
            "events": 4118,
            "period": "2000-2025",
            "markets": [
                "^N225",
                "^TPX",
                "000001.SS",
                "399001.SZ",
                "^KS11",
                "^NSEI",
                "^BSESN",
                "^STI",
                "^HSI",
                "^TWII",
                "^AXJO",
            ],
            "description": "Significant disasters across major Asian countries",
        },
    }
    return regional_data
