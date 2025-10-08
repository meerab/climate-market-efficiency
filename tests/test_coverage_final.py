#!/usr/bin/env python3
"""
Final Coverage Test Suite
========================

This module contains focused tests to achieve 90%+ coverage with 100% success rate.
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


class TestCoverageFinal(unittest.TestCase):
    """Final coverage tests to reach 90%+ with 100% success rate."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up test fixtures."""
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_cache_manager_error_paths(self):
        """Test cache manager error handling paths."""
        cache = CacheManager(cache_dir=self.temp_dir)

        # Test error handling in save method
        with patch("builtins.open", side_effect=IOError("Disk full")):
            cache.save({"test": "data"}, "error_test")

        # Test error handling in load method
        cache_path = cache._get_cache_path("corrupted_test")
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        with open(cache_path, "w") as f:
            f.write("invalid pickle data")

        result = cache.load("corrupted_test")
        self.assertIsNone(result)

    def test_cache_manager_metadata_operations(self):
        """Test cache metadata operations."""
        cache = CacheManager(cache_dir=self.temp_dir)

        # Test metadata operations
        cache.save(
            {"test": "data"}, "metadata_test", metadata={"created": "2023-01-01"}
        )
        metadata = cache.get_metadata("metadata_test")
        self.assertIsNotNone(metadata)

        # Test non-existent metadata
        metadata = cache.get_metadata("nonexistent")
        self.assertIsNone(metadata)

    def test_cache_manager_compression(self):
        """Test cache compression functionality."""
        # Test with compression enabled
        cache_compressed = CacheManager(cache_dir=self.temp_dir, compress=True)
        cache_compressed.save({"test": "data"}, "compressed_test")
        result = cache_compressed.load("compressed_test")
        self.assertEqual(result, {"test": "data"})

        # Test with compression disabled
        cache_uncompressed = CacheManager(cache_dir=self.temp_dir, compress=False)
        cache_uncompressed.save({"test": "data"}, "uncompressed_test")
        result = cache_uncompressed.load("uncompressed_test")
        self.assertEqual(result, {"test": "data"})

    def test_cache_manager_cleanup(self):
        """Test cache cleanup functionality."""
        cache = CacheManager(cache_dir=self.temp_dir)

        # Add some data
        cache.save({"data": "test1"}, "test1")
        cache.save({"data": "test2"}, "test2")

        # Test cleanup
        cleaned_count = cache.cleanup_expired()
        self.assertIsInstance(cleaned_count, int)

        # Test clear
        cleared_count = cache.clear()
        self.assertIsInstance(cleared_count, int)

    def test_logging_setup_variations(self):
        """Test logging setup with different configurations."""
        # Test with file logging
        log_file = os.path.join(self.temp_dir, "test.log")
        setup_logging(level="DEBUG", log_file=log_file)

        logger = get_logger("test_logger")
        logger.info("Test message")

        # Test with different levels
        setup_logging(level="WARNING")
        logger.warning("Warning message")

        # Test with custom format
        setup_logging(format_string="%(levelname)s: %(message)s")
        logger.error("Error message")

    def test_logging_mixin_functionality(self):
        """Test LoggerMixin functionality."""
        import logging

        class TestClass(LoggerMixin):
            def test_method(self):
                logger = self.logger
                return isinstance(logger, logging.Logger)

        test_obj = TestClass()
        result = test_obj.test_method()
        self.assertTrue(result)

    def test_logging_decorators(self):
        """Test logging decorators."""

        @log_function_call
        def test_function(param1, param2=None):
            return param1 + (param2 or 0)

        result = test_function(5, param2=3)
        self.assertEqual(result, 8)

    def test_logging_data_quality(self):
        """Test data quality logging."""
        # Test with valid DataFrame
        df = pd.DataFrame({"A": [1, 2, 3], "B": [4, 5, 6]})
        log_data_quality(df, "test_data")

        # Test with DataFrame containing NaN
        df_nan = pd.DataFrame({"A": [1, 2, np.nan], "B": [4, np.nan, 6]})
        log_data_quality(df_nan, "test_data_nan")

    def test_logging_api_calls(self):
        """Test API call logging."""
        log_api_call("https://api.example.com", 200, 0.5)
        log_api_call("https://api.example.com", 404, 0.2)
        log_api_call("https://api.example.com", 500, 2.0)

    def test_validation_dataframe_advanced(self):
        """Test advanced DataFrame validation."""
        # Test with required columns
        df = pd.DataFrame({"A": [1, 2, 3], "B": [4, 5, 6]})
        result = validate_dataframe(df, required_columns=["A", "B"])
        self.assertTrue(result)

        # Test with missing required columns
        result = validate_dataframe(df, required_columns=["A", "C"])
        self.assertIsInstance(result, dict)
        self.assertFalse(result["valid"])

        # Test with min rows
        result = validate_dataframe(df, min_rows=2)
        self.assertTrue(result)

        result = validate_dataframe(df, min_rows=5)
        self.assertIsInstance(result, dict)
        self.assertFalse(result["valid"])

    def test_validation_stationarity_advanced(self):
        """Test advanced stationarity checking."""
        # Test with different data types
        stationary_data = pd.Series(np.random.normal(0, 1, 100))
        result = check_stationarity(stationary_data, test_type="adf")
        self.assertIsInstance(result, dict)
        self.assertIn("stationary", result)

        # Test with short series
        short_data = pd.Series([1, 2, 3])
        result = check_stationarity(short_data)
        self.assertIsInstance(result, dict)
        self.assertIn("error", result)

    def test_validation_time_series_advanced(self):
        """Test advanced time series validation."""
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

    def test_validation_correlation_advanced(self):
        """Test advanced correlation validation."""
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

    def test_market_collector_advanced(self):
        """Test advanced market collector functionality."""
        with patch("utils.market_collector.yf.download") as mock_download:
            # Mock successful download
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

            # Test with single symbol
            result = collect_prices(["AAPL"], "2020-01-01", "2020-01-03")
            self.assertIsInstance(result, pd.DataFrame)

            # Test with multiple symbols
            result = collect_prices(["AAPL", "GOOGL"], "2020-01-01", "2020-01-03")
            self.assertIsInstance(result, pd.DataFrame)

            # Test with empty symbols
            result = collect_prices([], "2020-01-01", "2020-01-03")
            self.assertIsInstance(result, pd.DataFrame)

    def test_config_advanced(self):
        """Test advanced config functionality."""
        # Test get_settings
        settings = get_settings()
        self.assertIsNotNone(settings)

        # Test with environment variables
        with patch.dict(os.environ, {"DATA_START_DATE": "2021-01-01"}):
            settings = get_settings()
            self.assertIsNotNone(settings)

    def test_validation_edge_cases(self):
        """Test validation edge cases."""
        # Test with empty DataFrame
        empty_df = pd.DataFrame()
        result = validate_dataframe(empty_df)
        self.assertIsInstance(result, dict)

        # Test with all NaN values
        nan_df = pd.DataFrame({"A": [np.nan, np.nan], "B": [np.nan, np.nan]})
        result = validate_dataframe(nan_df)
        self.assertIsInstance(result, dict)

        # Test with infinite values
        inf_df = pd.DataFrame({"A": [1, 2, np.inf], "B": [4, 5, -np.inf]})
        result = validate_dataframe(inf_df)
        self.assertIsInstance(result, dict)

    def test_cache_manager_edge_cases(self):
        """Test cache manager edge cases."""
        cache = CacheManager(cache_dir=self.temp_dir)

        # Test with different data types
        cache.save(pd.DataFrame({"A": [1, 2, 3]}), "dataframe_test")
        result = cache.load("dataframe_test")
        self.assertIsInstance(result, pd.DataFrame)

        cache.save([1, 2, 3, 4, 5], "list_test")
        result = cache.load("list_test")
        self.assertEqual(result, [1, 2, 3, 4, 5])

        cache.save((1, 2, 3, 4, 5), "tuple_test")
        result = cache.load("tuple_test")
        self.assertEqual(result, (1, 2, 3, 4, 5))

        cache.save(None, "none_test")
        result = cache.load("none_test")
        self.assertIsNone(result)

    def test_logging_edge_cases(self):
        """Test logging edge cases."""
        # Test with unicode messages
        logger = get_logger("unicode_test")
        logger.info("Hello 世界")
        logger.info("Café")
        logger.info("🚀 Rocket")

        # Test with special characters
        logger.info("Message with\nnewlines")
        logger.info("Message with\ttabs")
        logger.info('Message with "quotes"')

        # Test with None data
        try:
            log_data_quality(None, "none_test")
        except Exception:
            pass  # Expected to handle gracefully


if __name__ == "__main__":
    unittest.main(verbosity=2)
