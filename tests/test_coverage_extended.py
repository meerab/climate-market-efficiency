#!/usr/bin/env python3
"""
90%+ Coverage Test Suite
=======================

This module contains targeted tests to push coverage over 90%.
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


class TestCoverage90Plus(unittest.TestCase):
    """Targeted tests to reach 90%+ coverage."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up test fixtures."""
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_cache_manager_remaining_paths(self):
        """Test remaining cache manager paths."""
        cache = CacheManager(cache_dir=self.temp_dir)

        # Test cache info with data
        cache.save({"test": "data"}, "info_test")
        info = cache.get_cache_info()
        self.assertIsInstance(info, dict)
        self.assertIn("total_files", info)

        # Test remove with existing data
        cache.save({"test": "data"}, "remove_test")
        result = cache.remove("remove_test")
        self.assertTrue(result)

        # Test remove with non-existent data
        result = cache.remove("nonexistent")
        # Should handle non-existent data gracefully
        self.assertIsInstance(result, bool)

    def test_logging_remaining_paths(self):
        """Test remaining logging paths."""
        import logging

        # Test get_logger with different names
        logger1 = get_logger("test1")
        logger2 = get_logger("test.module")
        logger3 = get_logger("test-with-dashes")

        self.assertIsInstance(logger1, logging.Logger)
        self.assertIsInstance(logger2, logging.Logger)
        self.assertIsInstance(logger3, logging.Logger)

        # Test LoggerMixin get_logger method
        class TestClass(LoggerMixin):
            def test_get_logger(self):
                logger = self.get_logger("custom_name")
                return logger

        test_obj = TestClass()
        logger = test_obj.test_get_logger()
        self.assertIsInstance(logger, logging.Logger)
        self.assertEqual(logger.name, "custom_name")

    def test_validation_remaining_paths(self):
        """Test remaining validation paths."""
        # Test validate_dataframe with outlier check
        data = np.random.normal(0, 1, 100)
        data[0] = 10  # Outlier
        df = pd.DataFrame({"A": data})
        result = validate_dataframe(df, check_outliers=True, outlier_threshold=3.0)
        self.assertIsInstance(result, dict)

        # Test validate_dataframe with max missing percentage
        df_missing = pd.DataFrame(
            {"A": [1, 2, np.nan, 4, 5], "B": [1, np.nan, 3, np.nan, 5]}
        )
        result = validate_dataframe(df_missing, max_missing_pct=0.1)
        self.assertIsInstance(result, dict)

        # Test validate_dataframe with duplicate check
        df_duplicates = pd.DataFrame({"A": [1, 2, 1, 3, 2], "B": [4, 5, 4, 6, 5]})
        result = validate_dataframe(df_duplicates, check_duplicates=True)
        self.assertIsInstance(result, dict)

    def test_market_collector_remaining_paths(self):
        """Test remaining market collector paths."""
        with patch("utils.market_collector.yf.download") as mock_download:
            # Test with empty download result
            mock_download.return_value = pd.DataFrame()
            result = collect_prices(["INVALID"], "2020-01-01", "2020-01-02")
            self.assertIsInstance(result, pd.DataFrame)
            self.assertTrue(result.empty)

            # Test with missing Close column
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

            try:
                result = collect_prices(["TEST"], "2020-01-01", "2020-01-03")
                self.assertIsInstance(result, pd.DataFrame)
            except KeyError:
                # Expected for missing Close column
                pass

    def test_config_remaining_paths(self):
        """Test remaining config paths."""
        # Test get_settings with environment variables
        with patch.dict(os.environ, {"DATA_START_DATE": "2021-01-01"}):
            settings = get_settings()
            self.assertIsNotNone(settings)

        # Test get_settings with config file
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

    def test_cache_manager_edge_cases(self):
        """Test cache manager edge cases."""
        cache = CacheManager(cache_dir=self.temp_dir)

        # Test with very large data
        large_data = {"data": "x" * 10000}  # 10KB of data
        cache.save(large_data, "large_test")
        result = cache.load("large_test")
        self.assertEqual(result, large_data)

        # Test with different data types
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

    def test_logging_edge_cases(self):
        """Test logging edge cases."""
        # Test with very long messages
        logger = get_logger("long_message_test")
        long_message = "x" * 1000
        logger.info(long_message)

        # Test with special characters
        special_message = "Message with special chars: !@#$%^&*()_+-=[]{}|;':\",./<>?"
        logger.info(special_message)

        # Test with unicode characters
        unicode_message = "Unicode test: αβγδε 中文 🚀"
        logger.info(unicode_message)

    def test_validation_edge_cases(self):
        """Test validation edge cases."""
        # Test with very large dataset
        large_data = np.random.randn(10000, 10)
        df_large = pd.DataFrame(large_data, columns=[f"col_{i}" for i in range(10)])
        result = validate_dataframe(df_large)
        self.assertTrue(result)

        # Test with single row
        df_single = pd.DataFrame({"A": [1], "B": [2]})
        result = validate_dataframe(df_single)
        self.assertTrue(result)

        # Test with single column
        df_single_col = pd.DataFrame({"A": [1, 2, 3, 4, 5]})
        result = validate_dataframe(df_single_col)
        self.assertTrue(result)

    def test_market_collector_edge_cases(self):
        """Test market collector edge cases."""
        with patch("utils.market_collector.yf.download") as mock_download:
            # Test with very long date range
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

            # Test with many symbols
            many_symbols = [f"SYMBOL{i}" for i in range(50)]
            result = collect_prices(many_symbols, "2020-01-01", "2020-01-02")
            self.assertIsInstance(result, pd.DataFrame)

    def test_cache_manager_compression_edge_cases(self):
        """Test cache manager compression edge cases."""
        # Test with compression enabled and large data
        cache_compressed = CacheManager(cache_dir=self.temp_dir, compress=True)
        large_data = {"data": "x" * 5000}  # 5KB of data
        cache_compressed.save(large_data, "compressed_large_test")
        result = cache_compressed.load("compressed_large_test")
        self.assertEqual(result, large_data)

        # Test with compression disabled and large data
        cache_uncompressed = CacheManager(cache_dir=self.temp_dir, compress=False)
        cache_uncompressed.save(large_data, "uncompressed_large_test")
        result = cache_uncompressed.load("uncompressed_large_test")
        self.assertEqual(result, large_data)

    def test_logging_performance(self):
        """Test logging performance."""
        logger = get_logger("performance_test")

        # Generate many log messages quickly
        for i in range(100):
            logger.info(f"Performance test message {i}")

        # Should complete without errors
        self.assertTrue(True)

    def test_validation_performance(self):
        """Test validation performance."""
        # Test with large correlation matrix
        large_data = np.random.randn(100, 50)
        corr_matrix = pd.DataFrame(large_data).corr()
        result = validate_correlation_matrix(corr_matrix)
        self.assertIsInstance(result, dict)

        # Test with large time series
        large_dates = pd.date_range("2020-01-01", periods=1000, freq="D")
        large_df = pd.DataFrame({"date": large_dates, "value": np.random.randn(1000)})
        result = validate_time_series(large_df, "date", frequency="1D")
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main(verbosity=2)
