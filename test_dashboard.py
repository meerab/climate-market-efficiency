#!/usr/bin/env python3
"""
Test Script for Climate Events Dashboard
=======================================

This script tests the dashboard components and data loading functionality.
"""

import json
import os
import sys

import pandas as pd

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def test_imports():
    """Test that all required modules can be imported."""
    print("Testing imports...")

    try:
        import streamlit as st

        print("✓ Streamlit imported successfully")
    except ImportError as e:
        print(f"✗ Streamlit import failed: {e}")
        return False

    try:
        import plotly.express as px
        import plotly.graph_objects as go

        print("✓ Plotly imported successfully")
    except ImportError as e:
        print(f"✗ Plotly import failed: {e}")
        return False

    try:
        import yfinance as yf

        print("✓ yfinance imported successfully")
    except ImportError as e:
        print(f"✗ yfinance import failed: {e}")
        return False

    try:
        from utils.data_loader import load_market_summary
        from utils.visualizations import create_metric_card

        print("✓ Custom modules imported successfully")
    except ImportError as e:
        print(f"✗ Custom modules import failed: {e}")
        return False

    return True


def test_data_loading():
    """Test data loading functionality."""
    print("\nTesting data loading...")

    try:
        from utils.data_loader import (
            load_asia_analysis,
            load_enhanced_analysis,
            load_event_study_results,
            load_market_summary,
        )

        # Test market summary
        market_summary = load_market_summary()
        if market_summary and "total_symbols" in market_summary:
            print("✓ Market summary loaded successfully")
        else:
            print("✗ Market summary loading failed")
            return False

        # Test enhanced analysis
        enhanced_analysis = load_enhanced_analysis()
        if enhanced_analysis:
            print("✓ Enhanced analysis loaded successfully")
        else:
            print("✗ Enhanced analysis loading failed")

        # Test Asia analysis
        asia_analysis = load_asia_analysis()
        if asia_analysis:
            print("✓ Asia analysis loaded successfully")
        else:
            print("✗ Asia analysis loading failed")

        # Test event study results
        event_results = load_event_study_results()
        if not event_results.empty:
            print("✓ Event study results loaded successfully")
        else:
            print("✗ Event study results loading failed")

        return True

    except Exception as e:
        print(f"✗ Data loading test failed: {e}")
        return False


def test_market_api():
    """Test market API functionality."""
    print("\nTesting market API...")

    try:
        from utils.market_api import get_market_quotes

        # Test with a simple symbol
        quotes = get_market_quotes(["SPY"])
        if quotes and "SPY" in quotes:
            print("✓ Market API working successfully")
            return True
        else:
            print("✗ Market API test failed")
            return False

    except Exception as e:
        print(f"✗ Market API test failed: {e}")
        return False


def test_file_structure():
    """Test that required files exist."""
    print("\nTesting file structure...")

    required_files = [
        "streamlit_app.py",
        "requirements_dashboard.txt",
        ".streamlit/config.toml",
        "utils/data_loader.py",
        "utils/visualizations.py",
        "utils/market_api.py",
        "pages/overview.py",
        "pages/event_study.py",
        "pages/climate_events.py",
        "pages/regional_comparison.py",
        "pages/live_markets.py",
        "pages/methodology.py",
    ]

    all_exist = True
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✓ {file_path} exists")
        else:
            print(f"✗ {file_path} missing")
            all_exist = False

    return all_exist


def test_data_files():
    """Test that data files exist."""
    print("\nTesting data files...")

    data_files = [
        "data/processed/comprehensive_market_summary.json",
        "data/processed/enhanced_analysis_report.json",
        "data/processed/asia_analysis_summary.json",
        "data/processed/streamlined_results_summary.csv",
    ]

    existing_files = []
    for file_path in data_files:
        if os.path.exists(file_path):
            print(f"✓ {file_path} exists")
            existing_files.append(file_path)
        else:
            print(f"⚠ {file_path} missing (optional)")

    if existing_files:
        print(f"✓ Found {len(existing_files)} data files")
        return True
    else:
        print("⚠ No data files found - dashboard will use mock data")
        return True


def main():
    """Run all tests."""
    print("🧪 Climate Events Dashboard Test Suite")
    print("=" * 50)

    tests = [
        ("File Structure", test_file_structure),
        ("Imports", test_imports),
        ("Data Files", test_data_files),
        ("Data Loading", test_data_loading),
        ("Market API", test_market_api),
    ]

    results = []
    for test_name, test_func in tests:
        print(f"\n🔍 Running {test_name} test...")
        result = test_func()
        results.append((test_name, result))

    print("\n" + "=" * 50)
    print("📊 Test Results Summary")
    print("=" * 50)

    passed = 0
    total = len(results)

    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        icon = "✓" if result else "✗"
        print(f"{icon} {test_name}: {status}")
        if result:
            passed += 1

    print(f"\nOverall: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! Dashboard is ready to run.")
        print("\nTo start the dashboard:")
        print("streamlit run streamlit_app.py")
    else:
        print(
            "⚠️ Some tests failed. Please fix the issues before running the dashboard."
        )

    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
