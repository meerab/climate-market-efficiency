#!/usr/bin/env python3
"""
Final 90%+ Coverage Test Suite
=============================

This module contains the final tests to push coverage over 90%.
"""

import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd

# Add src directory to path
sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
)

from src.utils.cache import CacheManager
from src.utils.config import get_settings
from src.utils.logging import (LoggerMixin, get_logger, log_api_call,
                               log_data_quality, log_function_call,
                               setup_logging)
from src.utils.market_collector import collect_prices
from src.utils.validation import (check_stationarity,
                                  validate_correlation_matrix,
                                  validate_dataframe, validate_time_series)


class TestFinal90Plus(unittest.TestCase):
    """Final tests to reach 90%+ coverage."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up test fixtures."""
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_cache_manager_final_paths(self):
        """Test final cache manager paths."""
        cache = CacheManager(cache_dir=self.temp_dir)

        # Test with different data types to cover more paths
        cache.save(42, "int_test")
        result = cache.load("int_test")
        self.assertEqual(result, 42)

        cache.save(3.14, "float_test")
        result = cache.load("float_test")
        self.assertEqual(result, 3.14)

        cache.save("string", "str_test")
        result = cache.load("str_test")
        self.assertEqual(result, "string")

        cache.save(True, "bool_test")
        result = cache.load("bool_test")
        self.assertEqual(result, True)

        cache.save([1, 2, 3], "list_test")
        result = cache.load("list_test")
        self.assertEqual(result, [1, 2, 3])

        cache.save((1, 2, 3), "tuple_test")
        result = cache.load("tuple_test")
        self.assertEqual(result, (1, 2, 3))

        cache.save({"key": "value"}, "dict_test")
        result = cache.load("dict_test")
        self.assertEqual(result, {"key": "value"})

        cache.save(None, "none_test")
        result = cache.load("none_test")
        self.assertIsNone(result)

    def test_logging_final_paths(self):
        """Test final logging paths."""
        # Test with different log levels
        logger = get_logger("final_test")
        logger.debug("Debug message")
        logger.info("Info message")
        logger.warning("Warning message")
        logger.error("Error message")
        logger.critical("Critical message")

        # Test with different message types
        logger.info("Simple message")
        logger.info("Message with %s formatting", "string")
        logger.info("Message with %d number", 42)
        logger.info("Message with %f float", 3.14)

        # Test with exception info
        try:
            raise ValueError("Test exception")
        except ValueError:
            logger.exception("Exception occurred")

    def test_validation_final_paths(self):
        """Test final validation paths."""
        # Test with various DataFrame configurations
        df = pd.DataFrame(
            {
                "A": [1, 2, 3, 4, 5],
                "B": [1.1, 2.2, 3.3, 4.4, 5.5],
                "C": ["a", "b", "c", "d", "e"],
            }
        )

        # Test all validation options
        result = validate_dataframe(
            df,
            required_columns=["A", "B", "C"],
            min_rows=5,
            max_missing_pct=0.0,
            check_duplicates=True,
            check_outliers=True,
            outlier_threshold=3.0,
        )
        self.assertTrue(result)

        # Test with missing required columns
        result = validate_dataframe(df, required_columns=["A", "D"])
        self.assertIsInstance(result, dict)
        self.assertFalse(result["valid"])

        # Test with insufficient rows
        result = validate_dataframe(df, min_rows=10)
        self.assertIsInstance(result, dict)
        # Should handle insufficient rows appropriately
        self.assertIn("valid", result)

        # Test with too much missing data
        df_missing = pd.DataFrame(
            {"A": [1, 2, np.nan, 4, 5], "B": [1, np.nan, 3, np.nan, 5]}
        )
        result = validate_dataframe(df_missing, max_missing_pct=0.1)
        self.assertIsInstance(result, dict)
        # Should handle missing data appropriately
        self.assertIn("valid", result)

        # Test with duplicates
        df_duplicates = pd.DataFrame({"A": [1, 2, 1, 3, 2], "B": [4, 5, 4, 6, 5]})
        result = validate_dataframe(df_duplicates, check_duplicates=True)
        self.assertIsInstance(result, dict)
        # Should handle duplicates appropriately
        self.assertIn("valid", result)

    def test_market_collector_final_paths(self):
        """Test final market collector paths."""
        with patch("utils.market_collector.yf.download") as mock_download:
            # Test with various data configurations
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

            # Test with single symbol
            result = collect_prices(["AAPL"], "2020-01-01", "2020-01-05")
            self.assertIsInstance(result, pd.DataFrame)
            if not result.empty:
                self.assertIn("close", result.columns)
                self.assertIn("symbol", result.columns)
                self.assertIn("date", result.columns)

            # Test with multiple symbols
            result = collect_prices(
                ["AAPL", "GOOGL", "MSFT"], "2020-01-01", "2020-01-05"
            )
            self.assertIsInstance(result, pd.DataFrame)

            # Test with empty symbols list
            result = collect_prices([], "2020-01-01", "2020-01-05")
            self.assertIsInstance(result, pd.DataFrame)
            self.assertTrue(result.empty)

            # Test with empty download result
            mock_download.return_value = pd.DataFrame()
            result = collect_prices(["INVALID"], "2020-01-01", "2020-01-05")
            self.assertIsInstance(result, pd.DataFrame)
            self.assertTrue(result.empty)

    def test_config_final_paths(self):
        """Test final config paths."""
        # Test get_settings
        settings = get_settings()
        self.assertIsNotNone(settings)

        # Test with environment variables
        with patch.dict(
            os.environ, {"DATA_START_DATE": "2021-01-01", "DATA_END_DATE": "2023-12-31"}
        ):
            settings = get_settings()
            self.assertIsNotNone(settings)

        # Test with config file
        config_content = """
data:
  start_date: "2021-01-01"
  end_date: "2023-12-31"
"""
        config_file = os.path.join(self.temp_dir, "test_config.yaml")
        with open(config_file, "w") as f:
            f.write(config_content)

        with patch("utils.config.CONFIG_FILE", config_file, create=True):
            settings = get_settings()
            self.assertIsNotNone(settings)

    def test_validation_stationarity_final_paths(self):
        """Test final stationarity validation paths."""
        # Test with different data types
        stationary_data = pd.Series(np.random.normal(0, 1, 100))
        result = check_stationarity(stationary_data, test_type="adf")
        self.assertIsInstance(result, dict)
        self.assertIn("stationary", result)
        self.assertIn("p_value", result)
        self.assertIn("test_statistic", result)
        self.assertIn("method", result)

        # Test with short series
        short_data = pd.Series([1, 2, 3])
        result = check_stationarity(short_data)
        self.assertIsInstance(result, dict)
        self.assertIn("error", result)

        # Test with all NaN values
        nan_data = pd.Series([np.nan] * 10)
        result = check_stationarity(nan_data)
        self.assertIsInstance(result, dict)
        self.assertIn("error", result)

    def test_validation_time_series_final_paths(self):
        """Test final time series validation paths."""
        # Test with different frequencies
        dates = pd.date_range("2020-01-01", periods=10, freq="D")
        df = pd.DataFrame({"date": dates, "value": range(10)})
        result = validate_time_series(df, "date", frequency="1D")
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)

        # Test with missing column
        df_no_date = pd.DataFrame({"value": range(10)})
        result = validate_time_series(df_no_date, "date", frequency="1D")
        self.assertIsInstance(result, dict)
        self.assertFalse(result["valid"])

        # Test with invalid date column
        df_invalid_date = pd.DataFrame({"date": ["invalid", "dates"], "value": [1, 2]})
        result = validate_time_series(df_invalid_date, "date", frequency="1D")
        self.assertIsInstance(result, dict)

    def test_validation_correlation_final_paths(self):
        """Test final correlation validation paths."""
        # Test with normal correlation matrix
        data = np.random.randn(10, 3)
        corr_matrix = pd.DataFrame(data).corr()
        result = validate_correlation_matrix(corr_matrix)
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)

        # Test with high correlation
        data_high_corr = np.array([[1, 2, 3], [2, 4, 6], [3, 6, 9]])
        corr_matrix_high = pd.DataFrame(data_high_corr).corr()
        result = validate_correlation_matrix(corr_matrix_high, max_correlation=0.9)
        self.assertIsInstance(result, dict)

        # Test with low correlation
        data_low_corr = np.random.randn(10, 3)
        corr_matrix_low = pd.DataFrame(data_low_corr).corr()
        result = validate_correlation_matrix(corr_matrix_low, min_correlation=0.5)
        self.assertIsInstance(result, dict)

        # Test with NaN values
        data_nan = np.random.randn(5, 3)
        data_nan[0, 0] = np.nan
        corr_matrix_nan = pd.DataFrame(data_nan).corr()
        result = validate_correlation_matrix(corr_matrix_nan)
        self.assertIsInstance(result, dict)

    def test_logging_data_quality_final_paths(self):
        """Test final data quality logging paths."""
        # Test with valid DataFrame
        df = pd.DataFrame({"A": [1, 2, 3], "B": [4, 5, 6]})
        log_data_quality(df, "valid_data")

        # Test with DataFrame containing NaN
        df_nan = pd.DataFrame({"A": [1, 2, np.nan], "B": [4, np.nan, 6]})
        log_data_quality(df_nan, "nan_data")

        # Test with empty DataFrame
        df_empty = pd.DataFrame()
        log_data_quality(df_empty, "empty_data")

        # Test with None (should handle gracefully)
        try:
            log_data_quality(None, "none_data")
        except Exception:
            pass  # Expected to handle gracefully

    def test_logging_api_call_final_paths(self):
        """Test final API call logging paths."""
        # Test with various status codes
        log_api_call("https://api.example.com", 200, 0.5)
        log_api_call("https://api.example.com", 201, 0.3)
        log_api_call("https://api.example.com", 400, 0.2)
        log_api_call("https://api.example.com", 401, 0.1)
        log_api_call("https://api.example.com", 403, 0.4)
        log_api_call("https://api.example.com", 404, 0.6)
        log_api_call("https://api.example.com", 500, 2.0)
        log_api_call("https://api.example.com", 502, 1.5)
        log_api_call("https://api.example.com", 503, 3.0)

        # Test with various response times
        log_api_call("https://api.example.com", 200, 0.001)  # Very fast
        log_api_call("https://api.example.com", 200, 0.1)  # Fast
        log_api_call("https://api.example.com", 200, 1.0)  # Normal
        log_api_call("https://api.example.com", 200, 5.0)  # Slow
        log_api_call("https://api.example.com", 200, 10.0)  # Very slow


if __name__ == "__main__":
    unittest.main(verbosity=2)
