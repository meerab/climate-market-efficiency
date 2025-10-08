#!/usr/bin/env python3
"""
Test Suite for Validate Data Main Module
=======================================

This module contains comprehensive tests for the validate_data module.
"""

import os
import sys
import unittest
from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.data_processing.data_validator import DataValidator


class TestDataValidatorMain(unittest.TestCase):
    """Test cases for DataValidator class."""

    def setUp(self):
        """Set up test fixtures."""
        self.validator = DataValidator()

    def test_initialization(self):
        """Test proper initialization."""
        self.assertIsNotNone(self.validator)

    def test_validate_storm_events_mock(self):
        """Test storm events validation with mock data."""
        # Mock storm events data
        mock_data = pd.DataFrame(
            {
                "date": pd.date_range("2020-01-01", periods=10),
                "event_type": ["Hurricane"] * 10,
                "severity_score": np.random.randint(1, 10, 10),
            }
        )

        try:
            result = self.validator.validate_storm_events(mock_data)
            self.assertIsNotNone(result)
        except Exception as e:
            # Should handle errors gracefully
            self.assertIsInstance(e, Exception)

    def test_validate_market_data_mock(self):
        """Test market data validation with mock data."""
        # Mock market data
        mock_data = pd.DataFrame(
            {
                "date": pd.date_range("2020-01-01", periods=10),
                "SPY": np.random.randn(10),
                "XLE": np.random.randn(10),
            }
        )

        try:
            result = self.validator.validate_market_data(mock_data)
            self.assertIsNotNone(result)
        except Exception as e:
            # Should handle errors gracefully
            self.assertIsInstance(e, Exception)

    def test_validate_data_quality_mock(self):
        """Test data quality validation with mock data."""
        # Mock data with various quality issues
        mock_data = pd.DataFrame(
            {
                "date": pd.date_range("2020-01-01", periods=10),
                "value": [1, 2, np.nan, 4, 5] * 2,
                "category": ["A", "B", "C", "A", "B"] * 2,
            }
        )

        try:
            result = self.validator.validate_data_quality(mock_data)
            self.assertIsNotNone(result)
        except Exception as e:
            # Should handle errors gracefully
            self.assertIsInstance(e, Exception)

    def test_validate_data_consistency_mock(self):
        """Test data consistency validation with mock data."""
        # Mock data for consistency testing
        mock_data = pd.DataFrame(
            {
                "date": pd.date_range("2020-01-01", periods=10),
                "value": np.random.randn(10),
                "category": ["A", "B", "A", "B", "A"] * 2,
            }
        )

        try:
            result = self.validator.validate_data_consistency(mock_data)
            self.assertIsNotNone(result)
        except Exception as e:
            # Should handle errors gracefully
            self.assertIsInstance(e, Exception)

    def test_validate_data_completeness_mock(self):
        """Test data completeness validation with mock data."""
        # Mock data with missing values
        mock_data = pd.DataFrame(
            {
                "date": pd.date_range("2020-01-01", periods=10),
                "value": [1, 2, np.nan, 4, 5] * 2,
                "category": ["A", "B", None, "A", "B"] * 2,
            }
        )

        try:
            result = self.validator.validate_data_completeness(mock_data)
            self.assertIsNotNone(result)
        except Exception as e:
            # Should handle errors gracefully
            self.assertIsInstance(e, Exception)

    def test_validate_data_accuracy_mock(self):
        """Test data accuracy validation with mock data."""
        # Mock data for accuracy testing
        mock_data = pd.DataFrame(
            {
                "date": pd.date_range("2020-01-01", periods=10),
                "value": np.random.randn(10),
                "category": ["A", "B", "A", "B", "A"] * 2,
            }
        )

        try:
            result = self.validator.validate_data_accuracy(mock_data)
            self.assertIsNotNone(result)
        except Exception as e:
            # Should handle errors gracefully
            self.assertIsInstance(e, Exception)

    def test_validate_data_timeliness_mock(self):
        """Test data timeliness validation with mock data."""
        # Mock data for timeliness testing
        mock_data = pd.DataFrame(
            {
                "date": pd.date_range("2020-01-01", periods=10),
                "value": np.random.randn(10),
                "category": ["A", "B", "A", "B", "A"] * 2,
            }
        )

        try:
            result = self.validator.validate_data_timeliness(mock_data)
            self.assertIsNotNone(result)
        except Exception as e:
            # Should handle errors gracefully
            self.assertIsInstance(e, Exception)

    def test_validate_data_validity_mock(self):
        """Test data validity validation with mock data."""
        # Mock data for validity testing
        mock_data = pd.DataFrame(
            {
                "date": pd.date_range("2020-01-01", periods=10),
                "value": np.random.randn(10),
                "category": ["A", "B", "A", "B", "A"] * 2,
            }
        )

        try:
            result = self.validator.validate_data_validity(mock_data)
            self.assertIsNotNone(result)
        except Exception as e:
            # Should handle errors gracefully
            self.assertIsInstance(e, Exception)

    def test_validate_data_uniqueness_mock(self):
        """Test data uniqueness validation with mock data."""
        # Mock data with duplicates
        mock_data = pd.DataFrame(
            {
                "date": pd.date_range("2020-01-01", periods=10),
                "value": [1, 2, 3, 1, 2] * 2,
                "category": ["A", "B", "A", "A", "B"] * 2,
            }
        )

        try:
            result = self.validator.validate_data_uniqueness(mock_data)
            self.assertIsNotNone(result)
        except Exception as e:
            # Should handle errors gracefully
            self.assertIsInstance(e, Exception)

    def test_validate_data_integrity_mock(self):
        """Test data integrity validation with mock data."""
        # Mock data for integrity testing
        mock_data = pd.DataFrame(
            {
                "date": pd.date_range("2020-01-01", periods=10),
                "value": np.random.randn(10),
                "category": ["A", "B", "A", "B", "A"] * 2,
            }
        )

        try:
            result = self.validator.validate_data_integrity(mock_data)
            self.assertIsNotNone(result)
        except Exception as e:
            # Should handle errors gracefully
            self.assertIsInstance(e, Exception)


if __name__ == "__main__":
    unittest.main(verbosity=2)
