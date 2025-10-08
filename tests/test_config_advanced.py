#!/usr/bin/env python3
"""
Advanced Test Suite for Config Module
====================================

This module contains comprehensive tests for edge cases and advanced scenarios
in the config utilities to achieve 90%+ coverage.
"""

import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, mock_open, patch

import yaml

# Add src directory to path
sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
)

from src.utils.config import (AnalysisConfig, DataConfig, LoggingConfig,
                              MarketConfig, OutputConfig, Settings,
                              get_settings)


class TestConfigAdvanced(unittest.TestCase):
    """Advanced test cases for config module."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up test fixtures."""
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_data_config_initialization(self):
        """Test DataConfig initialization with default values."""
        config = DataConfig()

        self.assertEqual(config.start_date, "2020-01-01")
        self.assertEqual(config.end_date, "2024-12-31")
        self.assertEqual(config.data_dir, "data")
        self.assertEqual(config.raw_dir, "data/raw")
        self.assertEqual(config.processed_dir, "data/processed")
        self.assertEqual(config.outputs_dir, "data/outputs")

    def test_data_config_initialization_with_custom_values(self):
        """Test DataConfig initialization with custom values."""
        config = DataConfig(
            start_date="2021-01-01", end_date="2023-12-31", data_dir="custom_data"
        )

        self.assertEqual(config.start_date, "2021-01-01")
        self.assertEqual(config.end_date, "2023-12-31")
        self.assertEqual(config.data_dir, "custom_data")

    def test_market_config_initialization(self):
        """Test MarketConfig initialization."""
        config = MarketConfig()

        self.assertEqual(config.symbols, ["SPY", "XLE", "QQQ", "IWM"])
        self.assertEqual(config.market_index, "SPY")
        self.assertEqual(config.estimation_window, 250)
        self.assertEqual(config.event_window, (-5, 5))

    def test_market_config_initialization_with_custom_values(self):
        """Test MarketConfig initialization with custom values."""
        config = MarketConfig(
            symbols=["AAPL", "GOOGL"], market_index="QQQ", estimation_window=180
        )

        self.assertEqual(config.symbols, ["AAPL", "GOOGL"])
        self.assertEqual(config.market_index, "QQQ")
        self.assertEqual(config.estimation_window, 180)

    def test_analysis_config_initialization(self):
        """Test AnalysisConfig initialization."""
        config = AnalysisConfig()

        self.assertEqual(config.significance_level, 0.05)
        self.assertEqual(config.min_events, 10)
        self.assertEqual(config.outlier_threshold, 3.0)
        self.assertTrue(config.robustness_checks)

    def test_analysis_config_initialization_with_custom_values(self):
        """Test AnalysisConfig initialization with custom values."""
        config = AnalysisConfig(
            significance_level=0.01,
            min_events=20,
            outlier_threshold=2.5,
            robustness_checks=False,
        )

        self.assertEqual(config.significance_level, 0.01)
        self.assertEqual(config.min_events, 20)
        self.assertEqual(config.outlier_threshold, 2.5)
        self.assertFalse(config.robustness_checks)

    def test_logging_config_initialization(self):
        """Test LoggingConfig initialization."""
        config = LoggingConfig()

        self.assertEqual(config.level, "INFO")
        self.assertEqual(config.log_dir, "logs")
        self.assertEqual(config.log_file, "logs/pipeline.log")
        self.assertEqual(config.max_file_size, "10MB")
        self.assertEqual(config.backup_count, 5)

    def test_logging_config_initialization_with_custom_values(self):
        """Test LoggingConfig initialization with custom values."""
        config = LoggingConfig(
            level="DEBUG", log_dir="custom_logs", max_file_size="20MB"
        )

        self.assertEqual(config.level, "DEBUG")
        self.assertEqual(config.log_dir, "custom_logs")
        self.assertEqual(config.max_file_size, "20MB")

    def test_output_config_initialization(self):
        """Test OutputConfig initialization."""
        config = OutputConfig()

        self.assertEqual(config.output_dir, "outputs")
        self.assertEqual(config.report_format, "html")
        self.assertTrue(config.include_charts)

    def test_output_config_initialization_with_custom_values(self):
        """Test OutputConfig initialization with custom values."""
        config = OutputConfig(
            output_dir="custom_outputs", report_format="pdf", include_charts=False
        )

        self.assertEqual(config.output_dir, "custom_outputs")
        self.assertEqual(config.report_format, "pdf")
        self.assertFalse(config.include_charts)

    def test_settings_initialization(self):
        """Test Settings initialization."""
        settings = Settings()

        self.assertIsInstance(settings.data, DataConfig)
        self.assertIsInstance(settings.market, MarketConfig)
        self.assertIsInstance(settings.analysis, AnalysisConfig)
        self.assertIsInstance(settings.logging, LoggingConfig)
        self.assertIsInstance(settings.output, OutputConfig)

    def test_settings_initialization_with_custom_configs(self):
        """Test Settings initialization with custom configs."""
        custom_data = DataConfig(start_date="2021-01-01")
        custom_market = MarketConfig(symbols=["AAPL"])

        settings = Settings(data=custom_data, market=custom_market)

        self.assertEqual(settings.data.start_date, "2021-01-01")
        self.assertEqual(settings.market.symbols, ["AAPL"])

    def test_get_settings_with_environment_variables(self):
        """Test get_settings with environment variables."""
        with patch.dict(
            os.environ,
            {
                "DATA_START_DATE": "2021-01-01",
                "DATA_END_DATE": "2023-12-31",
                "MARKET_SYMBOLS": "AAPL,GOOGL,MSFT",
                "ANALYSIS_SIGNIFICANCE_LEVEL": "0.01",
            },
        ):
            settings = get_settings()

            self.assertEqual(settings.data.start_date, "2021-01-01")
            self.assertEqual(settings.data.end_date, "2023-12-31")
            self.assertEqual(settings.market.symbols, ["AAPL", "GOOGL", "MSFT"])
            self.assertEqual(settings.analysis.significance_level, 0.01)

    def test_get_settings_with_config_file(self):
        """Test get_settings with config file."""
        config_content = """
data:
  start_date: "2021-01-01"
  end_date: "2023-12-31"
market:
  symbols: ["AAPL", "GOOGL"]
  market_index: "QQQ"
analysis:
  significance_level: 0.01
  min_events: 20
logging:
  level: "DEBUG"
cache:
  max_age_days: 14
"""

        config_file = os.path.join(self.temp_dir, "test_config.yaml")
        with open(config_file, "w") as f:
            f.write(config_content)

        with patch("utils.config.CONFIG_FILE", config_file):
            settings = get_settings()

            self.assertEqual(settings.data.start_date, "2021-01-01")
            self.assertEqual(settings.data.end_date, "2023-12-31")
            self.assertEqual(settings.market.symbols, ["AAPL", "GOOGL"])
            self.assertEqual(settings.market.market_index, "QQQ")
            self.assertEqual(settings.analysis.significance_level, 0.01)
            self.assertEqual(settings.analysis.min_events, 20)
            self.assertEqual(settings.logging.level, "DEBUG")
            self.assertEqual(settings.cache.max_age_days, 14)

    def test_get_settings_with_invalid_config_file(self):
        """Test get_settings with invalid config file."""
        config_file = os.path.join(self.temp_dir, "invalid_config.yaml")
        with open(config_file, "w") as f:
            f.write("invalid: yaml: content: [")

        with patch("utils.config.CONFIG_FILE", config_file):
            # Should fall back to defaults
            settings = get_settings()
            self.assertIsInstance(settings, Settings)

    def test_get_settings_with_missing_config_file(self):
        """Test get_settings with missing config file."""
        config_file = os.path.join(self.temp_dir, "nonexistent_config.yaml")

        with patch("utils.config.CONFIG_FILE", config_file):
            # Should fall back to defaults
            settings = get_settings()
            self.assertIsInstance(settings, Settings)

    def test_get_settings_with_partial_config_file(self):
        """Test get_settings with partial config file."""
        config_content = """
data:
  start_date: "2021-01-01"
# market section missing
analysis:
  significance_level: 0.01
# logging and cache sections missing
"""

        config_file = os.path.join(self.temp_dir, "partial_config.yaml")
        with open(config_file, "w") as f:
            f.write(config_content)

        with patch("utils.config.CONFIG_FILE", config_file):
            settings = get_settings()

            # Should use custom values where provided
            self.assertEqual(settings.data.start_date, "2021-01-01")
            self.assertEqual(settings.analysis.significance_level, 0.01)

            # Should use defaults for missing sections
            self.assertEqual(settings.market.symbols, ["SPY", "XLE", "QQQ", "IWM"])
            self.assertEqual(settings.logging.level, "INFO")
            self.assertEqual(settings.cache.max_age_days, 7)

    def test_config_validation_with_invalid_values(self):
        """Test config validation with invalid values."""
        # Test with invalid date format
        with self.assertRaises(ValueError):
            DataConfig(start_date="invalid-date")

        # Test with invalid significance level
        with self.assertRaises(ValueError):
            AnalysisConfig(significance_level=1.5)

        # Test with negative estimation window
        with self.assertRaises(ValueError):
            MarketConfig(estimation_window=-10)

    def test_config_with_none_values(self):
        """Test config with None values."""
        # Should handle None values gracefully
        config = DataConfig()
        self.assertIsNotNone(config.start_date)
        self.assertIsNotNone(config.end_date)

    def test_config_serialization(self):
        """Test config serialization."""
        settings = Settings()

        # Test that settings can be converted to dict
        settings_dict = settings.dict()
        self.assertIsInstance(settings_dict, dict)
        self.assertIn("data", settings_dict)
        self.assertIn("market", settings_dict)
        self.assertIn("analysis", settings_dict)
        self.assertIn("logging", settings_dict)
        self.assertIn("output", settings_dict)

    def test_config_json_serialization(self):
        """Test config JSON serialization."""
        settings = Settings()

        # Test that settings can be converted to JSON
        json_str = settings.json()
        self.assertIsInstance(json_str, str)
        self.assertIn('"data"', json_str)
        self.assertIn('"market"', json_str)

    def test_config_copy(self):
        """Test config copying."""
        settings = Settings()
        settings_copy = settings.copy()

        self.assertIsInstance(settings_copy, Settings)
        self.assertEqual(settings.data.start_date, settings_copy.data.start_date)
        self.assertEqual(settings.market.symbols, settings_copy.market.symbols)

    def test_config_with_environment_override(self):
        """Test config with environment variable override."""
        with patch.dict(
            os.environ,
            {
                "DATA_START_DATE": "2022-01-01",
                "MARKET_SYMBOLS": "TSLA,NVDA",
                "ANALYSIS_SIGNIFICANCE_LEVEL": "0.01",
                "LOGGING_LEVEL": "DEBUG",
                "OUTPUT_REPORT_FORMAT": "pdf",
            },
        ):
            settings = get_settings()

            self.assertEqual(settings.data.start_date, "2022-01-01")
            self.assertEqual(settings.market.symbols, ["TSLA", "NVDA"])
            self.assertEqual(settings.analysis.significance_level, 0.01)
            self.assertEqual(settings.logging.level, "DEBUG")
            self.assertEqual(settings.output.report_format, "pdf")

    def test_config_with_mixed_environment_and_file(self):
        """Test config with mixed environment variables and config file."""
        config_content = """
data:
  start_date: "2021-01-01"
market:
  symbols: ["AAPL", "GOOGL"]
analysis:
  significance_level: 0.05
"""

        config_file = os.path.join(self.temp_dir, "mixed_config.yaml")
        with open(config_file, "w") as f:
            f.write(config_content)

        with patch("utils.config.CONFIG_FILE", config_file):
            with patch.dict(
                os.environ,
                {
                    "DATA_END_DATE": "2023-12-31",
                    "MARKET_MARKET_INDEX": "QQQ",
                    "ANALYSIS_MIN_EVENTS": "25",
                },
            ):
                settings = get_settings()

                # File values
                self.assertEqual(settings.data.start_date, "2021-01-01")
                self.assertEqual(settings.market.symbols, ["AAPL", "GOOGL"])
                self.assertEqual(settings.analysis.significance_level, 0.05)

                # Environment overrides
                self.assertEqual(settings.data.end_date, "2023-12-31")
                self.assertEqual(settings.market.market_index, "QQQ")
                self.assertEqual(settings.analysis.min_events, 25)


if __name__ == "__main__":
    unittest.main(verbosity=2)
