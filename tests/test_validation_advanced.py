#!/usr/bin/env python3
"""
Advanced Test Suite for Validation Module
========================================

This module contains comprehensive tests for edge cases and advanced scenarios
in the validation utilities to achieve 90%+ coverage.
"""

import os
import sys
import unittest
from datetime import datetime, timedelta
from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd

# Add src directory to path
sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
)

from src.utils.validation import (check_stationarity,
                                  validate_correlation_matrix,
                                  validate_dataframe, validate_time_series)


class TestValidationAdvanced(unittest.TestCase):
    """Advanced test cases for validation module."""

    def test_validate_dataframe_with_required_columns(self):
        """Test validate_dataframe with required columns check."""
        df = pd.DataFrame({"A": [1, 2, 3], "B": [4, 5, 6]})

        # Test with required columns that exist
        result = validate_dataframe(df, required_columns=["A", "B"])
        self.assertTrue(result)

        # Test with required columns that don't exist
        result = validate_dataframe(df, required_columns=["A", "C"])
        self.assertIsInstance(result, dict)
        self.assertFalse(result["valid"])

    def test_validate_dataframe_with_min_rows(self):
        """Test validate_dataframe with minimum rows check."""
        df = pd.DataFrame({"A": [1, 2]})

        # Test with sufficient rows
        result = validate_dataframe(df, min_rows=2)
        self.assertTrue(result)

        # Test with insufficient rows
        result = validate_dataframe(df, min_rows=5)
        self.assertIsInstance(result, dict)
        self.assertFalse(result["valid"])

    def test_validate_dataframe_with_max_missing_percentage(self):
        """Test validate_dataframe with maximum missing percentage."""
        df = pd.DataFrame({"A": [1, 2, np.nan, 4, 5], "B": [1, np.nan, 3, np.nan, 5]})

        # Test with acceptable missing percentage
        result = validate_dataframe(df, max_missing_pct=0.5)
        self.assertTrue(result)

        # Test with too much missing data
        result = validate_dataframe(df, max_missing_pct=0.1)
        self.assertIsInstance(result, dict)
        self.assertFalse(result["valid"])

    def test_validate_dataframe_with_duplicate_check(self):
        """Test validate_dataframe with duplicate check."""
        df = pd.DataFrame({"A": [1, 2, 1, 3, 2], "B": [4, 5, 4, 6, 5]})

        # Test with duplicates allowed
        result = validate_dataframe(df, check_duplicates=False)
        self.assertTrue(result)

        # Test with duplicates not allowed
        result = validate_dataframe(df, check_duplicates=True)
        self.assertIsInstance(result, dict)
        self.assertFalse(result["valid"])

    def test_validate_dataframe_with_outlier_check(self):
        """Test validate_dataframe with outlier check."""
        # Create data with outliers
        data = np.random.normal(0, 1, 100)
        data[0] = 10  # Outlier
        data[1] = -10  # Outlier

        df = pd.DataFrame({"A": data})

        # Test with outlier check enabled
        result = validate_dataframe(df, check_outliers=True, outlier_threshold=3.0)
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)

    def test_validate_dataframe_with_all_checks(self):
        """Test validate_dataframe with all validation checks."""
        df = pd.DataFrame(
            {
                "A": [1, 2, 3, 4, 5],
                "B": [1.1, 2.2, 3.3, 4.4, 5.5],
                "C": ["a", "b", "c", "d", "e"],
            }
        )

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

    def test_check_stationarity_with_different_test_types(self):
        """Test check_stationarity with different test types."""
        # Create stationary data
        stationary_data = pd.Series(np.random.normal(0, 1, 100))

        # Test with ADF test
        result = check_stationarity(stationary_data, test_type="adf")
        self.assertIsInstance(result, dict)
        self.assertIn("stationary", result)
        self.assertIn("p_value", result)
        self.assertIn("test_statistic", result)
        self.assertIn("method", result)

    def test_check_stationarity_with_short_series(self):
        """Test check_stationarity with very short series."""
        short_data = pd.Series([1, 2])

        result = check_stationarity(short_data)
        self.assertIsInstance(result, dict)
        self.assertIn("error", result)
        self.assertFalse(result.get("stationary", True))

    def test_check_stationarity_with_all_nan_values(self):
        """Test check_stationarity with all NaN values."""
        nan_data = pd.Series([np.nan] * 10)

        result = check_stationarity(nan_data)
        self.assertIsInstance(result, dict)
        self.assertIn("error", result)

    def test_check_stationarity_with_constant_values(self):
        """Test check_stationarity with constant values."""
        constant_data = pd.Series([5] * 100)

        result = check_stationarity(constant_data)
        self.assertIsInstance(result, dict)
        self.assertIn("stationary", result)

    def test_check_stationarity_with_trending_data(self):
        """Test check_stationarity with trending data."""
        trending_data = pd.Series(np.arange(100) + np.random.normal(0, 0.1, 100))

        result = check_stationarity(trending_data)
        self.assertIsInstance(result, dict)
        self.assertIn("stationary", result)
        self.assertIn("p_value", result)

    def test_validate_time_series_with_different_frequencies(self):
        """Test validate_time_series with different frequencies."""
        # Daily frequency
        daily_dates = pd.date_range("2020-01-01", periods=10, freq="D")
        daily_df = pd.DataFrame({"date": daily_dates, "value": range(10)})

        result = validate_time_series(daily_df, "date", frequency="1D")
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)

        # Hourly frequency
        hourly_dates = pd.date_range("2020-01-01", periods=24, freq="H")
        hourly_df = pd.DataFrame({"date": hourly_dates, "value": range(24)})

        result = validate_time_series(hourly_df, "date", frequency="1H")
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)

    def test_validate_time_series_with_missing_dates(self):
        """Test validate_time_series with missing dates."""
        dates = pd.date_range("2020-01-01", periods=10, freq="D")
        # Remove some dates
        dates = dates.drop(dates[2:4])
        df = pd.DataFrame({"date": dates, "value": range(len(dates))})

        result = validate_time_series(df, "date", frequency="1D")
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)

    def test_validate_time_series_with_duplicate_dates(self):
        """Test validate_time_series with duplicate dates."""
        dates = pd.date_range("2020-01-01", periods=5, freq="D")
        # Add duplicate dates
        dates = dates.tolist() + dates[:2].tolist()
        df = pd.DataFrame({"date": dates, "value": range(len(dates))})

        result = validate_time_series(df, "date", frequency="1D")
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)

    def test_validate_time_series_with_invalid_date_column(self):
        """Test validate_time_series with invalid date column."""
        df = pd.DataFrame({"date": ["invalid", "dates"], "value": [1, 2]})

        result = validate_time_series(df, "date", frequency="1D")
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)

    def test_validate_time_series_with_nonexistent_column(self):
        """Test validate_time_series with non-existent date column."""
        df = pd.DataFrame({"value": [1, 2, 3]})

        result = validate_time_series(df, "nonexistent", frequency="1D")
        self.assertIsInstance(result, dict)
        self.assertFalse(result["valid"])

    def test_validate_correlation_matrix_with_perfect_correlation(self):
        """Test validate_correlation_matrix with perfect correlation."""
        # Create data with perfect correlation
        data = np.array([[1, 2, 3], [2, 4, 6], [3, 6, 9]])
        corr_matrix = pd.DataFrame(data).corr()

        result = validate_correlation_matrix(corr_matrix, max_correlation=0.9)
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)

    def test_validate_correlation_matrix_with_low_correlation(self):
        """Test validate_correlation_matrix with low correlation."""
        # Create data with low correlation
        data = np.random.randn(10, 3)
        corr_matrix = pd.DataFrame(data).corr()

        result = validate_correlation_matrix(corr_matrix, min_correlation=0.5)
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)

    def test_validate_correlation_matrix_with_nan_values(self):
        """Test validate_correlation_matrix with NaN values."""
        # Create correlation matrix with NaN values
        data = np.random.randn(5, 3)
        data[0, 0] = np.nan  # Introduce NaN
        corr_matrix = pd.DataFrame(data).corr()

        result = validate_correlation_matrix(corr_matrix)
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)

    def test_validate_correlation_matrix_with_single_column(self):
        """Test validate_correlation_matrix with single column."""
        # Single column correlation matrix
        data = np.random.randn(10, 1)
        corr_matrix = pd.DataFrame(data).corr()

        result = validate_correlation_matrix(corr_matrix)
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)

    def test_validate_correlation_matrix_with_empty_matrix(self):
        """Test validate_correlation_matrix with empty matrix."""
        empty_corr = pd.DataFrame()

        result = validate_correlation_matrix(empty_corr)
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)

    def test_validate_correlation_matrix_with_multicollinearity_check(self):
        """Test validate_correlation_matrix with multicollinearity check."""
        # Create data with high multicollinearity
        data = np.array([[1, 2, 3, 4], [2, 4, 6, 8], [3, 6, 9, 12], [4, 8, 12, 16]])
        corr_matrix = pd.DataFrame(data).corr()

        result = validate_correlation_matrix(
            corr_matrix, check_multicollinearity=True, max_correlation=0.8
        )
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)

    def test_validate_dataframe_with_mixed_data_types(self):
        """Test validate_dataframe with mixed data types."""
        df = pd.DataFrame(
            {
                "int_col": [1, 2, 3, 4, 5],
                "float_col": [1.1, 2.2, 3.3, 4.4, 5.5],
                "str_col": ["a", "b", "c", "d", "e"],
                "bool_col": [True, False, True, False, True],
                "date_col": pd.date_range("2020-01-01", periods=5),
            }
        )

        result = validate_dataframe(df)
        self.assertTrue(result)

    def test_validate_dataframe_with_infinite_values(self):
        """Test validate_dataframe with infinite values."""
        df = pd.DataFrame({"A": [1, 2, np.inf, 4, 5], "B": [1, -np.inf, 3, 4, 5]})

        result = validate_dataframe(df)
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)

    def test_validate_dataframe_with_very_large_dataset(self):
        """Test validate_dataframe with very large dataset."""
        # Create large dataset
        large_data = np.random.randn(10000, 10)
        df = pd.DataFrame(large_data, columns=[f"col_{i}" for i in range(10)])

        result = validate_dataframe(df)
        self.assertTrue(result)

    def test_check_stationarity_with_custom_parameters(self):
        """Test check_stationarity with custom parameters."""
        data = pd.Series(np.random.normal(0, 1, 200))

        result = check_stationarity(
            data, test_type="adf", max_lags=10, significance_level=0.01
        )

        self.assertIsInstance(result, dict)
        self.assertIn("stationary", result)
        self.assertIn("p_value", result)

    def test_validate_time_series_with_timezone_aware_dates(self):
        """Test validate_time_series with timezone-aware dates."""
        # Create timezone-aware dates
        dates = pd.date_range("2020-01-01", periods=10, freq="D", tz="UTC")
        df = pd.DataFrame({"date": dates, "value": range(10)})

        result = validate_time_series(df, "date", frequency="1D")
        self.assertIsInstance(result, dict)
        self.assertIn("valid", result)


if __name__ == "__main__":
    unittest.main(verbosity=2)
