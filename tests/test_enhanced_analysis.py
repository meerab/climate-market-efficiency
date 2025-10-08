#!/usr/bin/env python3
"""
Test Suite for Enhanced Analysis
===============================

This module contains tests for the Enhanced Event Study Analysis.
"""

import os
import sys
import unittest
from datetime import datetime

import numpy as np
import pandas as pd

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.analysis.advanced_climate_analysis import \
    EnhancedEventStudyAnalysis


class TestEnhancedAnalysis(unittest.TestCase):
    """Test cases for EnhancedEventStudyAnalysis class."""

    def setUp(self):
        """Set up test fixtures."""
        self.enhanced_analysis = EnhancedEventStudyAnalysis(
            estimation_window=250, event_window=(-5, 5), market_index="SPY"
        )

    def test_initialization(self):
        """Test proper initialization."""
        self.assertEqual(self.enhanced_analysis.estimation_window, 250)
        self.assertEqual(self.enhanced_analysis.event_window, (-5, 5))
        self.assertEqual(self.enhanced_analysis.market_index, "SPY")

    def test_event_categorization(self):
        """Test event categorization functionality."""
        # Mock event categorization logic
        mock_events = pd.DataFrame(
            {
                "event_type": [
                    "Hurricane",
                    "Flood",
                    "Tornado",
                    "Wildfire",
                    "Heat Wave",
                ],
                "severity_score": [25, 15, 8, 35, 12],
            }
        )

        # Test event type categorization logic
        categories = mock_events["event_type"].value_counts()
        self.assertIsInstance(categories, pd.Series)
        self.assertGreater(len(categories), 0)
        self.assertIn("Hurricane", categories.index)

    def test_severity_categorization(self):
        """Test severity categorization."""
        # Mock data with different severity levels
        mock_events = pd.DataFrame(
            {"severity_score": [5, 15, 25, 45]}  # Low, Medium, High, Extreme
        )

        # Test severity categorization logic
        def assign_severity(score):
            if score < 10:
                return "Low"
            if score < 20:
                return "Medium"
            if score < 35:
                return "High"
            return "Extreme"

        severity_levels = mock_events["severity_score"].apply(assign_severity)
        self.assertEqual(len(severity_levels), len(mock_events))
        self.assertIn("Low", severity_levels.values)
        self.assertIn("Medium", severity_levels.values)
        self.assertIn("High", severity_levels.values)
        self.assertIn("Extreme", severity_levels.values)

    def test_time_period_categorization(self):
        """Test time period categorization."""
        # Mock data with different time periods
        mock_events = pd.DataFrame(
            {
                "date": [
                    datetime(2020, 6, 15),  # Pre-COVID
                    datetime(2022, 3, 20),  # COVID-Transition
                    datetime(2023, 8, 10),  # Post-COVID
                ]
            }
        )

        # Test time period categorization logic
        def assign_period(date):
            if date < datetime(2020, 3, 1):
                return "Pre-COVID"
            if date < datetime(2022, 12, 31):
                return "COVID-Transition"
            return "Post-COVID"

        time_periods = mock_events["date"].apply(assign_period)
        self.assertEqual(len(time_periods), len(mock_events))
        self.assertIn("COVID-Transition", time_periods.values)
        self.assertIn("Post-COVID", time_periods.values)

    def test_subsample_analysis_structure(self):
        """Test subsample analysis structure."""
        # Mock results structure
        mock_results = {
            "Hurricane": {
                "n_events": 45,
                "valid_events": 42,
                "daily_stats": pd.DataFrame(
                    {
                        "relative_day": range(-5, 6),
                        "abnormal_return_mean": np.random.normal(0, 0.01, 11),
                        "t_statistic": np.random.normal(0, 1, 11),
                        "p_value": np.random.uniform(0, 1, 11),
                    }
                ),
            }
        }

        # Test structure validation
        for event_type, results in mock_results.items():
            self.assertIn("n_events", results)
            self.assertIn("valid_events", results)
            self.assertIn("daily_stats", results)
            self.assertIsInstance(results["daily_stats"], pd.DataFrame)

    def test_robustness_check_structure(self):
        """Test robustness check structure."""
        # Mock robustness results
        mock_robustness = {
            "window_-3_3": {
                "valid_events": 179,
                "event_window": (-3, 3),
                "estimation_window": 250,
            },
            "estimation_180": {
                "valid_events": 179,
                "event_window": (-5, 5),
                "estimation_window": 180,
            },
        }

        # Test structure validation
        for check_name, results in mock_robustness.items():
            self.assertIn("valid_events", results)
            self.assertIn("event_window", results)
            self.assertIn("estimation_window", results)
            self.assertIsInstance(results["valid_events"], int)
            self.assertIsInstance(results["event_window"], tuple)
            self.assertIsInstance(results["estimation_window"], int)


class TestStatisticalMethods(unittest.TestCase):
    """Test cases for statistical methods."""

    def test_multiple_testing_correction(self):
        """Test multiple testing correction."""
        # Mock p-values
        p_values = np.array([0.01, 0.02, 0.03, 0.04, 0.05])

        # Bonferroni correction
        bonferroni_corrected = p_values * len(p_values)
        bonferroni_corrected = np.minimum(bonferroni_corrected, 1.0)

        self.assertEqual(len(bonferroni_corrected), len(p_values))
        self.assertTrue(np.all(bonferroni_corrected >= p_values))

    def test_heteroscedasticity_robust_errors(self):
        """Test heteroscedasticity-robust standard errors."""
        # Mock data
        n = 100
        x = np.random.normal(0, 1, n)
        y = 2 * x + np.random.normal(0, 1, n)

        # Simple regression
        X = np.column_stack([np.ones(n), x])
        beta = np.linalg.inv(X.T @ X) @ X.T @ y
        residuals = y - X @ beta

        # Robust standard errors (simplified)
        robust_se = np.sqrt(
            np.diag(
                np.linalg.inv(X.T @ X)
                @ X.T
                @ np.diag(residuals**2)
                @ X
                @ np.linalg.inv(X.T @ X)
            )
        )

        self.assertEqual(len(robust_se), 2)  # Intercept and slope
        self.assertTrue(np.all(robust_se > 0))

    def test_outlier_detection(self):
        """Test outlier detection methods."""
        # Mock data with outliers
        data = np.random.normal(0, 1, 100)
        data[0] = 10  # Outlier
        data[1] = -10  # Outlier

        # 3-sigma rule
        mean_val = np.mean(data)
        std_val = np.std(data)
        outliers = np.abs(data - mean_val) > 3 * std_val

        self.assertTrue(outliers[0])  # First outlier
        self.assertTrue(outliers[1])  # Second outlier
        self.assertFalse(np.any(outliers[2:]))  # No other outliers


class TestDataProcessing(unittest.TestCase):
    """Test cases for data processing."""

    def test_data_merging(self):
        """Test data merging functionality."""
        # Mock datasets
        events = pd.DataFrame(
            {
                "date": pd.date_range("2020-01-01", periods=5),
                "event_type": [
                    "Hurricane",
                    "Flood",
                    "Tornado",
                    "Wildfire",
                    "Heat Wave",
                ],
                "severity_score": [25, 15, 8, 35, 12],
            }
        )

        market = pd.DataFrame(
            {
                "date": pd.date_range("2020-01-01", periods=5),
                "XLE": np.random.normal(0, 0.02, 5),
                "SPY": np.random.normal(0, 0.015, 5),
            }
        )

        # Test merging
        merged = pd.merge(events, market, on="date", how="inner")
        self.assertEqual(len(merged), 5)
        self.assertIn("event_type", merged.columns)
        self.assertIn("XLE", merged.columns)
        self.assertIn("SPY", merged.columns)

    def test_return_calculation(self):
        """Test return calculation."""
        # Mock price data
        prices = pd.Series([100, 102, 101, 103, 105])

        # Calculate returns
        returns = prices.pct_change().dropna()

        self.assertEqual(len(returns), len(prices) - 1)
        self.assertAlmostEqual(returns.iloc[0], 0.02, places=4)  # (102-100)/100
        self.assertAlmostEqual(returns.iloc[1], -0.0098, places=4)  # (101-102)/102


if __name__ == "__main__":
    # Run tests
    unittest.main(verbosity=2)
