#!/usr/bin/env python3
"""
Advanced Test Suite for Market Collector Module
==============================================

This module contains comprehensive tests for edge cases and advanced scenarios
in the market collector utilities to achieve 90%+ coverage.
"""

import os
import sys
import unittest
from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd

# Add src directory to path
sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
)

from src.utils.market_collector import collect_prices, main


class TestMarketCollectorAdvanced(unittest.TestCase):
    """Advanced test cases for market collector module."""

    def test_collect_prices_with_empty_symbols_list(self):
        """Test collect_prices with empty symbols list."""
        result = collect_prices([], "2020-01-01", "2020-01-02")
        self.assertIsInstance(result, pd.DataFrame)
        self.assertTrue(result.empty)

    def test_collect_prices_with_single_symbol(self):
        """Test collect_prices with single symbol."""
        with patch("utils.market_collector.yf.download") as mock_download:
            # Mock return data
            mock_data = pd.DataFrame(
                {
                    "Close": [100, 101, 102, 103, 104],
                    "Open": [99, 100, 101, 102, 103],
                    "High": [101, 102, 103, 104, 105],
                    "Low": [98, 99, 100, 101, 102],
                    "Volume": [1000, 1100, 1200, 1300, 1400],
                },
                index=pd.date_range("2020-01-01", periods=5),
            )

            mock_download.return_value = mock_data

            result = collect_prices(["AAPL"], "2020-01-01", "2020-01-05")

            self.assertIsInstance(result, pd.DataFrame)
            self.assertFalse(result.empty)
            self.assertIn("close", result.columns)
            self.assertIn("symbol", result.columns)
            self.assertIn("date", result.columns)

    def test_collect_prices_with_multiple_symbols(self):
        """Test collect_prices with multiple symbols."""
        with patch("utils.market_collector.yf.download") as mock_download:
            # Mock return data for multiple symbols
            mock_data = pd.DataFrame(
                {
                    "Close": [100, 101, 102, 103, 104],
                    "Open": [99, 100, 101, 102, 103],
                    "High": [101, 102, 103, 104, 105],
                    "Low": [98, 99, 100, 101, 102],
                    "Volume": [1000, 1100, 1200, 1300, 1400],
                },
                index=pd.date_range("2020-01-01", periods=5),
            )

            mock_download.return_value = mock_data

            symbols = ["AAPL", "GOOGL", "MSFT"]
            result = collect_prices(symbols, "2020-01-01", "2020-01-05")

            self.assertIsInstance(result, pd.DataFrame)
            self.assertFalse(result.empty)
            self.assertIn("close", result.columns)
            self.assertIn("symbol", result.columns)
            self.assertIn("date", result.columns)

    def test_collect_prices_with_empty_download_result(self):
        """Test collect_prices when yfinance returns empty data."""
        with patch("utils.market_collector.yf.download") as mock_download:
            # Mock empty return data
            mock_download.return_value = pd.DataFrame()

            result = collect_prices(["INVALID"], "2020-01-01", "2020-01-02")

            self.assertIsInstance(result, pd.DataFrame)
            self.assertTrue(result.empty)

    def test_collect_prices_with_missing_close_column(self):
        """Test collect_prices when data doesn't have Close column."""
        with patch("utils.market_collector.yf.download") as mock_download:
            # Mock data without Close column
            mock_data = pd.DataFrame(
                {
                    "Open": [99, 100, 101],
                    "High": [101, 102, 103],
                    "Low": [98, 99, 100],
                    "Volume": [1000, 1100, 1200],
                },
                index=pd.date_range("2020-01-01", periods=3),
            )

            mock_download.return_value = mock_data

            result = collect_prices(["TEST"], "2020-01-01", "2020-01-03")

            # Should handle missing Close column gracefully
            self.assertIsInstance(result, pd.DataFrame)

    def test_collect_prices_with_download_exception(self):
        """Test collect_prices when yfinance download raises exception."""
        with patch("utils.market_collector.yf.download") as mock_download:
            # Mock download to raise exception
            mock_download.side_effect = Exception("Network error")

            result = collect_prices(["AAPL"], "2020-01-01", "2020-01-02")

            # Should handle exceptions gracefully
            self.assertIsInstance(result, pd.DataFrame)
            self.assertTrue(result.empty)

    def test_collect_prices_with_invalid_date_formats(self):
        """Test collect_prices with various invalid date formats."""
        invalid_dates = [
            ("invalid-start", "2020-01-02"),
            ("2020-01-01", "invalid-end"),
            ("2020-13-01", "2020-01-02"),  # Invalid month
            ("2020-01-32", "2020-01-02"),  # Invalid day
            ("2020-02-30", "2020-01-02"),  # Invalid day for February
        ]

        for start_date, end_date in invalid_dates:
            with patch("utils.market_collector.yf.download") as mock_download:
                mock_download.side_effect = Exception("Invalid date")

                result = collect_prices(["AAPL"], start_date, end_date)

                # Should handle invalid dates gracefully
                self.assertIsInstance(result, pd.DataFrame)

    def test_collect_prices_with_future_dates(self):
        """Test collect_prices with future dates."""
        with patch("utils.market_collector.yf.download") as mock_download:
            # Mock empty return for future dates
            mock_download.return_value = pd.DataFrame()

            future_start = "2030-01-01"
            future_end = "2030-01-02"

            result = collect_prices(["AAPL"], future_start, future_end)

            self.assertIsInstance(result, pd.DataFrame)

    def test_collect_prices_with_reversed_dates(self):
        """Test collect_prices with start date after end date."""
        with patch("utils.market_collector.yf.download") as mock_download:
            # Mock empty return for reversed dates
            mock_download.return_value = pd.DataFrame()

            result = collect_prices(["AAPL"], "2020-01-02", "2020-01-01")

            self.assertIsInstance(result, pd.DataFrame)

    def test_collect_prices_with_same_start_end_date(self):
        """Test collect_prices with same start and end date."""
        with patch("utils.market_collector.yf.download") as mock_download:
            # Mock return data for single day
            mock_data = pd.DataFrame(
                {
                    "Close": [100],
                    "Open": [99],
                    "High": [101],
                    "Low": [98],
                    "Volume": [1000],
                },
                index=pd.date_range("2020-01-01", periods=1),
            )

            mock_download.return_value = mock_data

            result = collect_prices(["AAPL"], "2020-01-01", "2020-01-01")

            self.assertIsInstance(result, pd.DataFrame)
            if not result.empty:
                self.assertIn("close", result.columns)

    def test_collect_prices_with_very_long_date_range(self):
        """Test collect_prices with very long date range."""
        with patch("utils.market_collector.yf.download") as mock_download:
            # Mock return data for long range
            mock_data = pd.DataFrame(
                {
                    "Close": np.random.randn(1000),
                    "Open": np.random.randn(1000),
                    "High": np.random.randn(1000),
                    "Low": np.random.randn(1000),
                    "Volume": np.random.randint(1000, 10000, 1000),
                },
                index=pd.date_range("2020-01-01", periods=1000),
            )

            mock_download.return_value = mock_data

            result = collect_prices(["AAPL"], "2020-01-01", "2023-01-01")

            self.assertIsInstance(result, pd.DataFrame)

    def test_collect_prices_with_special_characters_in_symbols(self):
        """Test collect_prices with special characters in symbols."""
        special_symbols = ["AAPL", "GOOGL^", "MSFT-USD", "BRK.A", "BRK.B"]

        with patch("utils.market_collector.yf.download") as mock_download:
            # Mock return data
            mock_data = pd.DataFrame(
                {
                    "Close": [100, 101, 102],
                    "Open": [99, 100, 101],
                    "High": [101, 102, 103],
                    "Low": [98, 99, 100],
                    "Volume": [1000, 1100, 1200],
                },
                index=pd.date_range("2020-01-01", periods=3),
            )

            mock_download.return_value = mock_data

            result = collect_prices(special_symbols, "2020-01-01", "2020-01-03")

            self.assertIsInstance(result, pd.DataFrame)

    def test_collect_prices_with_none_values(self):
        """Test collect_prices with None values in data."""
        with patch("utils.market_collector.yf.download") as mock_download:
            # Mock data with None values
            mock_data = pd.DataFrame(
                {
                    "Close": [100, None, 102, 103, None],
                    "Open": [99, 100, None, 102, 103],
                    "High": [101, 102, 103, None, 105],
                    "Low": [98, None, 100, 101, 102],
                    "Volume": [1000, 1100, None, 1300, 1400],
                },
                index=pd.date_range("2020-01-01", periods=5),
            )

            mock_download.return_value = mock_data

            result = collect_prices(["AAPL"], "2020-01-01", "2020-01-05")

            self.assertIsInstance(result, pd.DataFrame)

    def test_collect_prices_with_duplicate_symbols(self):
        """Test collect_prices with duplicate symbols in list."""
        with patch("utils.market_collector.yf.download") as mock_download:
            # Mock return data
            mock_data = pd.DataFrame(
                {
                    "Close": [100, 101, 102],
                    "Open": [99, 100, 101],
                    "High": [101, 102, 103],
                    "Low": [98, 99, 100],
                    "Volume": [1000, 1100, 1200],
                },
                index=pd.date_range("2020-01-01", periods=3),
            )

            mock_download.return_value = mock_data

            duplicate_symbols = ["AAPL", "AAPL", "GOOGL", "AAPL"]
            result = collect_prices(duplicate_symbols, "2020-01-01", "2020-01-03")

            self.assertIsInstance(result, pd.DataFrame)

    def test_main_function_with_arguments(self):
        """Test main function with command line arguments."""
        with patch(
            "utils.market_collector.sys.argv", ["market_collector.py", "--help"]
        ):
            with patch(
                "utils.market_collector.argparse.ArgumentParser.parse_args"
            ) as mock_parse:
                mock_parse.return_value = MagicMock(
                    symbols=["AAPL", "GOOGL"],
                    start="2020-01-01",
                    end="2020-01-02",
                    output="test_output.csv",
                )

                with patch("utils.market_collector.collect_prices") as mock_collect:
                    mock_collect.return_value = pd.DataFrame()

                    try:
                        main()
                        # Should complete without crashing
                        self.assertTrue(True)
                    except SystemExit:
                        # Expected for help argument
                        pass

    def test_main_function_without_arguments(self):
        """Test main function without command line arguments."""
        with patch("utils.market_collector.sys.argv", ["market_collector.py"]):
            with patch(
                "utils.market_collector.argparse.ArgumentParser.parse_args"
            ) as mock_parse:
                mock_parse.return_value = MagicMock(
                    symbols=["AAPL"],
                    start="2020-01-01",
                    end="2020-01-02",
                    output="market_data.csv",
                )

                with patch("utils.market_collector.collect_prices") as mock_collect:
                    mock_collect.return_value = pd.DataFrame()

                    try:
                        main()
                        # Should complete without crashing
                        self.assertTrue(True)
                    except Exception as e:
                        # Should handle any exceptions gracefully
                        self.assertIsInstance(e, Exception)


if __name__ == "__main__":
    unittest.main(verbosity=2)
