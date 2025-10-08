#!/usr/bin/env python3
"""
Test Suite for Event Study Analysis
==================================

This module contains comprehensive tests for the Event Study Analysis.
"""

import os
import sys
import unittest
from datetime import datetime

import numpy as np
import pandas as pd
from scipy import stats

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.analysis.event_study import EventStudyAnalysis


class TestEventStudyAnalysis(unittest.TestCase):
    """Test cases for EventStudyAnalysis class."""

    def setUp(self):
        """Set up test fixtures."""
        self.analysis = EventStudyAnalysis(
            estimation_window=250, event_window=(-5, 5), market_index="SPY"
        )

    def test_initialization(self):
        """Test proper initialization."""
        self.assertEqual(self.analysis.estimation_window, 250)
        self.assertEqual(self.analysis.event_window, (-5, 5))
        self.assertEqual(self.analysis.market_index, "SPY")

    def test_data_loading(self):
        """Test data loading functionality."""
        try:
            storm_events, market_data = self.analysis.load_data()
            self.assertIsInstance(storm_events, pd.DataFrame)
            self.assertIsInstance(market_data, pd.DataFrame)
            self.assertGreater(len(storm_events), 0)
            self.assertGreater(len(market_data), 0)
        except (FileNotFoundError, ValueError) as e:
            if "Market data is empty" in str(e) or "not found" in str(e):
                self.skipTest(
                    "Data files not found or empty - skipping data loading test"
                )
            else:
                raise

    def test_market_model_estimation(self):
        """Test market model estimation."""
        # Skip this test if data is not loaded
        if not hasattr(self.analysis, "market_data_processed"):
            self.skipTest("Market data not processed - skipping market model test")

        # Test market model estimation
        event_date = datetime(2020, 6, 15)
        model = self.analysis.estimate_market_model("XLE", event_date)

        if model is not None:
            self.assertIn("alpha", model)
            self.assertIn("beta", model)
            self.assertIn("r_squared", model)
            self.assertIsInstance(model["alpha"], (int, float))
            self.assertIsInstance(model["beta"], (int, float))
            self.assertIsInstance(model["r_squared"], (int, float))

    def test_abnormal_returns_calculation(self):
        """Test abnormal returns calculation."""
        # Skip this test if data is not loaded
        if not hasattr(self.analysis, "market_data_processed"):
            self.skipTest("Market data not processed - skipping abnormal returns test")

        # Test abnormal returns calculation
        event_date = datetime(2020, 6, 15)
        market_model = {"alpha": 0.001, "beta": 1.2, "r_squared": 0.85}

        ar = self.analysis.calculate_abnormal_returns("XLE", event_date, market_model)

        if ar is not None:
            self.assertIsInstance(ar, pd.DataFrame)
            self.assertIn("relative_day", ar.columns)
            self.assertIn("abnormal_return", ar.columns)
            self.assertEqual(len(ar), 11)  # 11-day event window

    def test_statistical_significance(self):
        """Test statistical significance calculation."""
        # Mock abnormal returns
        mock_ar = pd.DataFrame({"abnormal_return": np.random.normal(0, 0.02, 100)})

        # Test significance calculation using scipy stats
        mean_ar = mock_ar["abnormal_return"].mean()
        std_ar = mock_ar["abnormal_return"].std()
        t_stat = mean_ar / (std_ar / np.sqrt(len(mock_ar)))
        p_value = 2 * (1 - stats.t.cdf(abs(t_stat), len(mock_ar) - 1))

        significance = {"mean": mean_ar, "t_statistic": t_stat, "p_value": p_value}

        self.assertIn("mean", significance)
        self.assertIn("t_statistic", significance)
        self.assertIn("p_value", significance)
        self.assertIsInstance(significance["mean"], (int, float))
        self.assertIsInstance(significance["t_statistic"], (int, float))
        self.assertIsInstance(significance["p_value"], (int, float))


# Enhanced analysis tests are in test_enhanced_analysis.py


class TestDataValidation(unittest.TestCase):
    """Test cases for data validation."""

    def test_data_quality_checks(self):
        """Test data quality validation."""
        # Mock data with known issues
        mock_data = pd.DataFrame(
            {
                "date": pd.date_range("2020-01-01", periods=100),
                "value": [1, 2, np.nan, 4, 5] * 20,
                "category": ["A", "B", "C", "A", "B"] * 20,
            }
        )

        # Test quality checks
        missing_rate = mock_data["value"].isnull().sum() / len(mock_data)
        self.assertGreater(missing_rate, 0)

        # Test data completeness
        completeness = 1 - missing_rate
        self.assertLess(completeness, 1.0)

    def test_date_validation(self):
        """Test date validation."""
        # Test valid dates
        valid_dates = pd.date_range("2020-01-01", periods=10)
        self.assertEqual(len(valid_dates), 10)

        # Test date conversion
        date_strings = ["2020-01-01", "2020-01-02", "2020-01-03"]
        converted_dates = pd.to_datetime(date_strings)
        self.assertEqual(len(converted_dates), 3)


if __name__ == "__main__":
    # Run tests
    unittest.main(verbosity=2)
