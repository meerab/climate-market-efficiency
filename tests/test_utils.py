#!/usr/bin/env python3
"""
Test Suite for Utils Module
===========================

This module contains tests for the utility functions in src/utils/.
"""

import os
import sys
import unittest
from unittest.mock import MagicMock, patch

# Add src directory to path
sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
)

from src.utils.config import get_settings
from src.utils.logging import get_logger, setup_logging
from src.utils.validation import (check_stationarity,
                                  validate_correlation_matrix,
                                  validate_dataframe, validate_time_series)


class TestConfig(unittest.TestCase):
    """Test cases for config module."""

    def test_get_settings(self):
        """Test settings loading functionality."""
        settings = get_settings()
        self.assertIsNotNone(settings)


class TestLogging(unittest.TestCase):
    """Test cases for logging module."""

    def test_get_logger(self):
        """Test logger creation."""
        logger = get_logger("test_logger")
        self.assertIsNotNone(logger)
        self.assertEqual(logger.name, "test_logger")

    def test_setup_logging(self):
        """Test logging setup."""
        # This should not raise an exception
        setup_logging()
        self.assertTrue(True)


class TestValidation(unittest.TestCase):
    """Test cases for validation module."""

    def test_validate_dataframe_basic(self):
        """Test basic dataframe validation."""
        import pandas as pd

        # Test with valid dataframe
        df = pd.DataFrame({"A": [1, 2, 3], "B": [4, 5, 6]})
        result = validate_dataframe(df)
        self.assertTrue(result)

    def test_validate_dataframe_empty(self):
        """Test validation with empty dataframe."""
        import pandas as pd

        # Test with empty dataframe
        df = pd.DataFrame()
        result = validate_dataframe(df)
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)
        self.assertFalse(result["valid"])

    def test_validate_dataframe_with_missing_values(self):
        """Test validation with missing values."""
        import pandas as pd

        # Test with missing values
        df = pd.DataFrame({"A": [1, 2, None], "B": [4, None, 6]})
        result = validate_dataframe(df, max_missing_pct=0.1)
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)

    def test_validate_dataframe_with_duplicates(self):
        """Test validation with duplicate rows."""
        import pandas as pd

        # Test with duplicates
        df = pd.DataFrame({"A": [1, 2, 1], "B": [4, 5, 4]})
        result = validate_dataframe(df, check_duplicates=True)
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)

    def test_validate_dataframe_with_outliers(self):
        """Test validation with outliers."""
        import numpy as np
        import pandas as pd

        # Test with outliers
        data = np.random.normal(0, 1, 100)
        data[0] = 10  # Outlier
        df = pd.DataFrame({"A": data})
        result = validate_dataframe(df, check_outliers=True)
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)

    def test_check_stationarity(self):
        """Test stationarity checking."""
        import numpy as np
        import pandas as pd

        # Test with stationary data
        stationary_data = pd.Series(np.random.normal(0, 1, 100))
        result = check_stationarity(stationary_data)
        self.assertIsInstance(result, dict)
        self.assertIn("stationary", result)
        self.assertIn("p_value", result)

    def test_check_stationarity_short_series(self):
        """Test stationarity checking with short series."""
        import pandas as pd

        # Test with short series
        short_data = pd.Series([1, 2, 3])
        result = check_stationarity(short_data)
        self.assertIsInstance(result, dict)
        self.assertIn("error", result)

    def test_validate_time_series(self):
        """Test time series validation."""
        import pandas as pd

        # Test with valid time series
        dates = pd.date_range("2020-01-01", periods=10)
        df = pd.DataFrame({"date": dates, "value": range(10)})
        result = validate_time_series(df, "date", frequency="1D")
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)

    def test_validate_correlation_matrix(self):
        """Test correlation matrix validation."""
        import numpy as np
        import pandas as pd

        # Test with correlation matrix
        data = np.random.randn(10, 3)
        corr_matrix = pd.DataFrame(data).corr()
        result = validate_correlation_matrix(corr_matrix)
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)


if __name__ == "__main__":
    unittest.main(verbosity=2)
