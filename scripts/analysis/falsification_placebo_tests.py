#!/usr/bin/env python3
"""
Falsification and Placebo Tests for Climate Event Study Analysis
================================================================

This script implements comprehensive identification tests to validate the event study methodology:
1. Falsification Tests: Test for abnormal returns in pre-event periods where none should exist
2. Placebo Tests: Generate fake event dates to test if methodology picks up noise
3. Systematic Shift Tests: Test if effects are specific to exact event timing

Author: Research Assistant
Date: December 19, 2024
"""

import argparse
import os

# Import the base EventStudyAnalysis class
import sys
import warnings
from typing import Dict, List, Optional, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats
from sklearn.linear_model import LinearRegression

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from event_study import EventStudyAnalysis

warnings.filterwarnings("ignore")


class FalsificationPlaceboTests(EventStudyAnalysis):
    """
    Extended Event Study Analysis with Falsification and Placebo Tests.

    This class extends the base EventStudyAnalysis to include rigorous identification
    tests that validate the causal interpretation of event study results.
    """

    def __init__(
        self,
        estimation_window: int = 250,
        event_window: tuple = (-5, 5),
        market_index: str = "SPY",
        symbols: Optional[List[str]] = None,
    ):
        """
        Initialize Falsification and Placebo Tests.

        Parameters:
        -----------
        estimation_window : int
            Number of trading days for market model estimation (default: 250)
        event_window : tuple
            Event window in days (start, end) relative to event date (default: -5 to +5)
        market_index : str
            Market index symbol for market model (default: 'SPY')
        symbols : list
            List of market symbols to analyze
        """
        super().__init__(estimation_window, event_window, market_index, symbols)

        # Storage for test results
        self.falsification_results = {}
        self.placebo_results = {}
        self.systematic_shift_results = {}

        # Set random seed for reproducibility
        np.random.seed(42)

    def run_falsification_tests(self, min_severity: float = 5.0) -> Dict:
        """
        Run falsification tests on pre-event periods.

        Tests abnormal returns in periods before events where no effect should exist.
        This validates that our methodology doesn't pick up spurious correlations
        or pre-existing trends.

        Parameters:
        -----------
        min_severity : float
            Minimum severity score for events to include

        Returns:
        --------
        dict : Results for all markets and pre-event windows
        """
        print("🔍 RUNNING FALSIFICATION TESTS")
        print("Testing pre-event periods where no abnormal returns should exist...")
        print("=" * 60)

        # Load data if not already loaded
        if self.storm_events is None or self.market_data_processed is None:
            self.load_data()
            self.prepare_market_data()

        # Get significant events
        significant_events = self.identify_events(min_severity)

        if len(significant_events) == 0:
            print("❌ No significant events found for falsification tests")
            return {}

        print(
            f"✓ Testing {len(significant_events)} events across {len(self.symbols)} markets"
        )

        # Define pre-event windows to test
        falsification_windows = [
            (-60, -30),  # Two months before (outside estimation window)
            (-90, -60),  # Three months before
            (-120, -90),  # Four months before
            (-250, -120),  # Within estimation window (should be zero by construction)
        ]

        results = {}

        for symbol in self.symbols:
            print(f"\n📊 Testing {symbol}...")
            symbol_results = {}

            for window_name, (start_day, end_day) in enumerate(falsification_windows):
                window_label = f"[{start_day},{end_day}]"
                print(f"  Testing window {window_label}...")

                # Calculate abnormal returns for this pre-event window
                ar_results = self._calculate_pre_event_ar(
                    symbol, significant_events, start_day, end_day
                )

                if ar_results is not None:
                    # Calculate statistics
                    ar_values = ar_results["abnormal_return"].values
                    mean_ar = np.mean(ar_values) * 10000  # Convert to basis points
                    std_ar = np.std(ar_values) * 10000
                    n_obs = len(ar_values)

                    # Calculate t-statistic
                    if std_ar > 0:
                        t_stat = mean_ar / (std_ar / np.sqrt(n_obs))
                        p_value = 2 * (1 - stats.t.cdf(abs(t_stat), n_obs - 1))
                    else:
                        t_stat = 0
                        p_value = 1.0

                    symbol_results[window_label] = {
                        "mean_ar": mean_ar,
                        "std_ar": std_ar,
                        "t_stat": t_stat,
                        "p_value": p_value,
                        "n_obs": n_obs,
                        "ar_values": ar_values,
                    }

                    print(
                        f"    AR: {mean_ar:.1f} bps, t: {t_stat:.2f}, p: {p_value:.3f}"
                    )
                else:
                    symbol_results[window_label] = None
                    print(f"    ❌ Insufficient data for window {window_label}")

            results[symbol] = symbol_results

        self.falsification_results = results
        return results

    def _calculate_pre_event_ar(
        self, symbol: str, events: pd.DataFrame, start_day: int, end_day: int
    ) -> Optional[pd.DataFrame]:
        """
        Calculate abnormal returns for a pre-event window.

        Parameters:
        -----------
        symbol : str
            Market symbol
        events : pd.DataFrame
            Event dates
        start_day : int
            Start day relative to event (negative)
        end_day : int
            End day relative to event (negative)

        Returns:
        --------
        pd.DataFrame or None : Abnormal returns for the window
        """
        all_ar_data = []

        for _, event in events.iterrows():
            event_date = pd.to_datetime(event["date"])

            # Calculate AR for this event's pre-event window
            ar_data = self._calculate_single_event_ar(
                symbol, event_date, start_day, end_day
            )

            if ar_data is not None:
                all_ar_data.append(ar_data)

        if len(all_ar_data) == 0:
            return None

        return pd.concat(all_ar_data, ignore_index=True)

    def _calculate_single_event_ar(
        self, symbol: str, event_date: pd.Timestamp, start_day: int, end_day: int
    ) -> Optional[pd.DataFrame]:
        """
        Calculate abnormal returns for a single event's pre-event window.

        Parameters:
        -----------
        symbol : str
            Market symbol
        event_date : pd.Timestamp
            Event date
        start_day : int
            Start day relative to event
        end_day : int
            End day relative to event

        Returns:
        --------
        pd.DataFrame or None : Abnormal returns for this event
        """
        # Define the pre-event window
        window_start = event_date + pd.Timedelta(days=start_day)
        window_end = event_date + pd.Timedelta(days=end_day)

        # Get market data for this window
        window_data = self.market_data_processed[
            (self.market_data_processed["date"] >= window_start)
            & (self.market_data_processed["date"] <= window_end)
        ].copy()

        if len(window_data) == 0:
            return None

        # Estimate market model using data BEFORE this pre-event window
        # Use estimation window ending at start_day - 1
        estimation_end = window_start - pd.Timedelta(days=1)
        estimation_start = estimation_end - pd.Timedelta(days=self.estimation_window)

        estimation_data = self.market_data_processed[
            (self.market_data_processed["date"] >= estimation_start)
            & (self.market_data_processed["date"] <= estimation_end)
        ].copy()

        if len(estimation_data) < 50:
            return None

        # Fit market model
        market_model = self._fit_market_model(symbol, estimation_data)
        if market_model is None:
            return None

        # Calculate abnormal returns for the pre-event window
        chosen_index = market_model.get("market_index", self.market_index)
        market_col = f"{chosen_index}_returns"

        if market_col not in window_data.columns:
            fallback_cols = [c for c in window_data.columns if c.endswith("_returns")]
            if not fallback_cols:
                return None
            market_col = fallback_cols[0]

        market_returns = window_data[market_col].values
        expected_returns = market_model["alpha"] + market_model["beta"] * market_returns
        actual_returns = window_data[f"{symbol}_returns"].values

        abnormal_returns = actual_returns - expected_returns

        # Create results DataFrame
        results = pd.DataFrame(
            {
                "date": window_data["date"],
                "actual_return": actual_returns,
                "expected_return": expected_returns,
                "abnormal_return": abnormal_returns,
                "market_return": market_returns,
                "relative_day": (window_data["date"] - event_date).dt.days,
            }
        )

        return results

    def _fit_market_model(self, symbol: str, data: pd.DataFrame) -> Optional[Dict]:
        """
        Fit market model for given symbol and data.

        Parameters:
        -----------
        symbol : str
            Market symbol
        data : pd.DataFrame
            Market data for estimation

        Returns:
        --------
        dict or None : Market model parameters
        """
        # Determine appropriate market index
        available_cols = set(data.columns)
        index_candidates = [self.market_index, "SPY", "EZU", "EEM", "VWO"]

        for col in available_cols:
            if col.endswith("_returns"):
                idx_sym = col[:-8]
                if idx_sym not in index_candidates:
                    index_candidates.append(idx_sym)

        chosen_index = None
        for idx in index_candidates:
            if f"{idx}_returns" in available_cols:
                chosen_index = idx
                break

        if chosen_index is None:
            return None

        # Prepare data for regression
        y = data.get(f"{symbol}_returns")
        Xs = data.get(f"{chosen_index}_returns")

        if y is None or Xs is None:
            return None

        y = y.values
        X = Xs.values.reshape(-1, 1)

        # Remove NaN values
        mask = ~(np.isnan(y) | np.isnan(X.flatten()))
        y = y[mask]
        X = X[mask]

        if len(y) < 30:
            return None

        # Fit market model
        model = LinearRegression()
        model.fit(X, y)

        alpha = model.intercept_
        beta = model.coef_[0]

        # Calculate R-squared
        y_pred = model.predict(X)
        r_squared = 1 - np.sum((y - y_pred) ** 2) / np.sum((y - np.mean(y)) ** 2)

        # Calculate standard error
        residuals = y - y_pred
        std_error = np.std(residuals)

        return {
            "alpha": alpha,
            "beta": beta,
            "r_squared": r_squared,
            "std_error": std_error,
            "n_obs": len(y),
            "market_index": chosen_index,
        }

    def run_placebo_tests(
        self, n_iterations: int = 1000, min_severity: float = 5.0
    ) -> Dict:
        """
        Run placebo tests with fake event dates.

        Generates fake event dates matched by month and weekday to test if our
        methodology produces false positives. This validates that significant
        results are due to real events rather than methodological artifacts.

        Parameters:
        -----------
        n_iterations : int
            Number of placebo iterations to run (default: 1000)
        min_severity : float
            Minimum severity score for events to include

        Returns:
        --------
        dict : Placebo test results for all markets
        """
        print(f"\n🎲 RUNNING PLACEBO TESTS ({n_iterations} iterations)")
        print("Generating fake event dates to test methodology...")
        print("=" * 60)

        # Load data if not already loaded
        if self.storm_events is None or self.market_data_processed is None:
            self.load_data()
            self.prepare_market_data()

        # Get significant events
        significant_events = self.identify_events(min_severity)

        if len(significant_events) == 0:
            print("❌ No significant events found for placebo tests")
            return {}

        print(
            f"✓ Testing {len(significant_events)} events across {len(self.symbols)} markets"
        )
        print(f"✓ Running {n_iterations} placebo iterations")

        results = {}

        for symbol in self.symbols:
            print(f"\n📊 Testing {symbol}...")
            symbol_results = []

            for iteration in range(n_iterations):
                if iteration % 100 == 0:
                    print(f"  Iteration {iteration}/{n_iterations}...")

                # Generate fake event dates
                fake_events = self._generate_fake_events(significant_events)

                # Calculate AR for fake events
                fake_ar = self._calculate_placebo_ar(symbol, fake_events)

                if fake_ar is not None:
                    symbol_results.append(fake_ar)

            # Calculate distribution statistics
            if len(symbol_results) > 0:
                ar_values = np.array(symbol_results)
                mean_ar = np.mean(ar_values) * 10000  # Convert to basis points
                std_ar = np.std(ar_values) * 10000
                median_ar = np.median(ar_values) * 10000

                # Calculate percentiles
                percentiles = np.percentile(
                    ar_values * 10000, [1, 5, 10, 25, 75, 90, 95, 99]
                )

                results[symbol] = {
                    "mean_ar": mean_ar,
                    "std_ar": std_ar,
                    "median_ar": median_ar,
                    "percentiles": percentiles,
                    "all_ar_values": ar_values,
                    "n_iterations": len(symbol_results),
                }

                print(
                    f"    Placebo distribution: Mean={mean_ar:.2f}, SD={std_ar:.2f} bps"
                )
            else:
                results[symbol] = None
                print(f"    ❌ No valid placebo iterations for {symbol}")

        self.placebo_results = results
        return results

    def _generate_fake_events(self, real_events: pd.DataFrame) -> pd.DataFrame:
        """
        Generate fake event dates matched by month and weekday.

        Parameters:
        -----------
        real_events : pd.DataFrame
            Real event dates

        Returns:
        --------
        pd.DataFrame : Fake event dates
        """
        fake_events = real_events.copy()

        # Get date range for fake events
        min_date = self.market_data_processed["date"].min()
        max_date = self.market_data_processed["date"].max()

        # Ensure we have enough buffer for estimation window
        earliest_fake_date = min_date + pd.Timedelta(days=self.estimation_window + 20)
        latest_fake_date = max_date - pd.Timedelta(days=20)

        fake_dates = []

        for _, event in real_events.iterrows():
            original_date = pd.to_datetime(event["date"])
            original_month = original_date.month
            original_weekday = original_date.weekday()

            # Generate candidate fake dates in the same month
            candidate_dates = []
            for year in range(earliest_fake_date.year, latest_fake_date.year + 1):
                try:
                    # Try to find a date in the same month and weekday
                    candidate_date = pd.Timestamp(
                        year=year, month=original_month, day=1
                    )

                    # Find the first occurrence of the target weekday in this month
                    days_to_add = (original_weekday - candidate_date.weekday()) % 7
                    candidate_date += pd.Timedelta(days=days_to_add)

                    # If this date is valid and within our range
                    if earliest_fake_date <= candidate_date <= latest_fake_date:
                        candidate_dates.append(candidate_date)

                except ValueError:
                    continue

            # If no candidates in same month, try adjacent months
            if not candidate_dates:
                for month_offset in [-1, 1]:
                    try:
                        target_month = original_month + month_offset
                        if target_month < 1:
                            target_month = 12
                            target_year = year - 1
                        elif target_month > 12:
                            target_month = 1
                            target_year = year + 1
                        else:
                            target_year = year

                        candidate_date = pd.Timestamp(
                            year=target_year, month=target_month, day=1
                        )
                        days_to_add = (original_weekday - candidate_date.weekday()) % 7
                        candidate_date += pd.Timedelta(days=days_to_add)

                        if earliest_fake_date <= candidate_date <= latest_fake_date:
                            candidate_dates.append(candidate_date)
                    except ValueError:
                        continue

            # Select random candidate date
            if candidate_dates:
                fake_date = np.random.choice(candidate_dates)
            else:
                # Fallback: random date in valid range
                days_range = (latest_fake_date - earliest_fake_date).days
                random_days = np.random.randint(0, days_range)
                fake_date = earliest_fake_date + pd.Timedelta(days=random_days)

            fake_dates.append(fake_date)

        fake_events["date"] = fake_dates
        return fake_events

    def _calculate_placebo_ar(
        self, symbol: str, fake_events: pd.DataFrame
    ) -> Optional[float]:
        """
        Calculate average abnormal return for fake events.

        Parameters:
        -----------
        symbol : str
            Market symbol
        fake_events : pd.DataFrame
            Fake event dates

        Returns:
        --------
        float or None : Average abnormal return
        """
        ar_values = []

        for _, event in fake_events.iterrows():
            event_date = pd.to_datetime(event["date"])

            # Estimate market model
            market_model = self.estimate_market_model(symbol, event_date)
            if market_model is None:
                continue

            # Calculate abnormal returns for event window
            ar_data = self.calculate_abnormal_returns(symbol, event_date, market_model)
            if ar_data is not None:
                # Get event-day AR (relative_day = 0)
                event_day_ar = ar_data[ar_data["relative_day"] == 0]
                if len(event_day_ar) > 0:
                    ar_values.append(event_day_ar["abnormal_return"].iloc[0])

        if len(ar_values) > 0:
            return np.mean(ar_values)
        else:
            return None

    def run_systematic_shift_tests(self, min_severity: float = 5.0) -> Dict:
        """
        Run systematic shift tests by shifting event dates.

        Tests if effects are specific to exact event timing by shifting
        event dates by fixed amounts (+30, +60, +90, +120 days).

        Parameters:
        -----------
        min_severity : float
            Minimum severity score for events to include

        Returns:
        --------
        dict : Systematic shift test results
        """
        print(f"\n🔄 RUNNING SYSTEMATIC SHIFT TESTS")
        print("Testing if effects are specific to exact event timing...")
        print("=" * 60)

        # Load data if not already loaded
        if self.storm_events is None or self.market_data_processed is None:
            self.load_data()
            self.prepare_market_data()

        # Get significant events
        significant_events = self.identify_events(min_severity)

        if len(significant_events) == 0:
            print("❌ No significant events found for systematic shift tests")
            return {}

        print(
            f"✓ Testing {len(significant_events)} events across {len(self.symbols)} markets"
        )

        # Define shift amounts (in days)
        shift_amounts = [0, 30, 60, 90, 120]  # 0 = real events

        results = {}

        for symbol in self.symbols:
            print(f"\n📊 Testing {symbol}...")
            symbol_results = {}

            for shift_days in shift_amounts:
                if shift_days == 0:
                    print(f"  Testing real events (shift = 0 days)...")
                else:
                    print(f"  Testing shift = +{shift_days} days...")

                # Calculate AR for shifted events
                ar_results = self._calculate_shifted_ar(
                    symbol, significant_events, shift_days
                )

                if ar_results is not None:
                    ar_values = ar_results["abnormal_return"].values
                    mean_ar = np.mean(ar_values) * 10000  # Convert to basis points
                    std_ar = np.std(ar_values) * 10000
                    n_obs = len(ar_values)

                    # Calculate t-statistic
                    if std_ar > 0:
                        t_stat = mean_ar / (std_ar / np.sqrt(n_obs))
                        p_value = 2 * (1 - stats.t.cdf(abs(t_stat), n_obs - 1))
                    else:
                        t_stat = 0
                        p_value = 1.0

                    symbol_results[shift_days] = {
                        "mean_ar": mean_ar,
                        "std_ar": std_ar,
                        "t_stat": t_stat,
                        "p_value": p_value,
                        "n_obs": n_obs,
                        "ar_values": ar_values,
                    }

                    significance = (
                        "***"
                        if p_value < 0.01
                        else "**"
                        if p_value < 0.05
                        else "*"
                        if p_value < 0.10
                        else ""
                    )
                    print(
                        f"    AR: {mean_ar:.1f} bps, t: {t_stat:.2f}, p: {p_value:.3f} {significance}"
                    )
                else:
                    symbol_results[shift_days] = None
                    print(f"    ❌ Insufficient data for shift = {shift_days} days")

            results[symbol] = symbol_results

        self.systematic_shift_results = results
        return results

    def _calculate_shifted_ar(
        self, symbol: str, events: pd.DataFrame, shift_days: int
    ) -> Optional[pd.DataFrame]:
        """
        Calculate abnormal returns for shifted event dates.

        Parameters:
        -----------
        symbol : str
            Market symbol
        events : pd.DataFrame
            Event dates
        shift_days : int
            Number of days to shift events

        Returns:
        --------
        pd.DataFrame or None : Abnormal returns for shifted events
        """
        all_ar_data = []

        for _, event in events.iterrows():
            original_date = pd.to_datetime(event["date"])
            shifted_date = original_date + pd.Timedelta(days=shift_days)

            # Estimate market model using original event date
            market_model = self.estimate_market_model(symbol, original_date)
            if market_model is None:
                continue

            # Calculate abnormal returns for shifted event date
            ar_data = self.calculate_abnormal_returns(
                symbol, shifted_date, market_model
            )
            if ar_data is not None:
                all_ar_data.append(ar_data)

        if len(all_ar_data) == 0:
            return None

        return pd.concat(all_ar_data, ignore_index=True)

    def compare_real_vs_placebo(self, real_results: Dict) -> Dict:
        """
        Compare real event study results with placebo distributions.

        Parameters:
        -----------
        real_results : dict
            Real event study results

        Returns:
        --------
        dict : Comparison statistics
        """
        if not self.placebo_results:
            print("❌ No placebo results available. Run placebo tests first.")
            return {}

        comparison = {}

        for symbol in self.symbols:
            if symbol not in real_results or symbol not in self.placebo_results:
                continue

            real_ar = (
                real_results[symbol].get("mean_ar", 0) / 10000
            )  # Convert back to decimal
            placebo_stats = self.placebo_results[symbol]

            if placebo_stats is None:
                continue

            placebo_mean = placebo_stats["mean_ar"] / 10000
            placebo_std = placebo_stats["std_ar"] / 10000

            # Calculate z-score
            if placebo_std > 0:
                z_score = (real_ar - placebo_mean) / placebo_std
            else:
                z_score = 0

            # Calculate empirical p-value
            placebo_values = placebo_stats["all_ar_values"]
            if len(placebo_values) > 0:
                # P(|Placebo AR| > |Real AR|)
                empirical_p = np.mean(np.abs(placebo_values) >= np.abs(real_ar))

                # Calculate percentile
                percentile = stats.percentileofscore(placebo_values, real_ar)
            else:
                empirical_p = 1.0
                percentile = 50.0

            comparison[symbol] = {
                "real_ar": real_ar * 10000,  # Back to basis points
                "placebo_mean": placebo_mean * 10000,
                "placebo_std": placebo_std * 10000,
                "z_score": z_score,
                "empirical_p": empirical_p,
                "percentile": percentile,
            }

        return comparison

    def save_results(self, output_dir: str = "reports"):
        """
        Save all test results to CSV files.

        Parameters:
        -----------
        output_dir : str
            Directory to save results
        """
        os.makedirs(output_dir, exist_ok=True)

        # Save falsification test results
        if self.falsification_results:
            self._save_falsification_results(output_dir)

        # Save placebo test results
        if self.placebo_results:
            self._save_placebo_results(output_dir)

        # Save systematic shift results
        if self.systematic_shift_results:
            self._save_systematic_shift_results(output_dir)

    def _save_falsification_results(self, output_dir: str):
        """Save falsification test results to CSV."""
        rows = []

        for symbol, symbol_results in self.falsification_results.items():
            for window, results in symbol_results.items():
                if results is not None:
                    rows.append(
                        {
                            "symbol": symbol,
                            "window": window,
                            "mean_ar": results["mean_ar"],
                            "std_ar": results["std_ar"],
                            "t_stat": results["t_stat"],
                            "p_value": results["p_value"],
                            "n_obs": results["n_obs"],
                        }
                    )

        df = pd.DataFrame(rows)
        df.to_csv(f"{output_dir}/falsification_tests_results.csv", index=False)
        print(
            f"✓ Saved falsification results to {output_dir}/falsification_tests_results.csv"
        )

    def _save_placebo_results(self, output_dir: str):
        """Save placebo test results to CSV."""
        # Summary statistics
        summary_rows = []
        detailed_rows = []

        for symbol, results in self.placebo_results.items():
            if results is not None:
                summary_rows.append(
                    {
                        "symbol": symbol,
                        "mean_ar": results["mean_ar"],
                        "std_ar": results["std_ar"],
                        "median_ar": results["median_ar"],
                        "p1": results["percentiles"][0],
                        "p5": results["percentiles"][1],
                        "p10": results["percentiles"][2],
                        "p25": results["percentiles"][3],
                        "p75": results["percentiles"][4],
                        "p90": results["percentiles"][5],
                        "p95": results["percentiles"][6],
                        "p99": results["percentiles"][7],
                        "n_iterations": results["n_iterations"],
                    }
                )

                # Detailed results for appendix
                for i, ar_value in enumerate(results["all_ar_values"]):
                    detailed_rows.append(
                        {
                            "symbol": symbol,
                            "iteration": i,
                            "ar_value": ar_value * 10000,  # Convert to basis points
                        }
                    )

        # Save summary
        summary_df = pd.DataFrame(summary_rows)
        summary_df.to_csv(f"{output_dir}/placebo_tests_summary.csv", index=False)
        print(f"✓ Saved placebo summary to {output_dir}/placebo_tests_summary.csv")

        # Save detailed results
        detailed_df = pd.DataFrame(detailed_rows)
        detailed_df.to_csv(f"{output_dir}/placebo_tests_detailed.csv", index=False)
        print(
            f"✓ Saved placebo detailed results to {output_dir}/placebo_tests_detailed.csv"
        )

    def _save_systematic_shift_results(self, output_dir: str):
        """Save systematic shift test results to CSV."""
        rows = []

        for symbol, symbol_results in self.systematic_shift_results.items():
            for shift_days, results in symbol_results.items():
                if results is not None:
                    rows.append(
                        {
                            "symbol": symbol,
                            "shift_days": shift_days,
                            "mean_ar": results["mean_ar"],
                            "std_ar": results["std_ar"],
                            "t_stat": results["t_stat"],
                            "p_value": results["p_value"],
                            "n_obs": results["n_obs"],
                        }
                    )

        df = pd.DataFrame(rows)
        df.to_csv(f"{output_dir}/systematic_shift_results.csv", index=False)
        print(
            f"✓ Saved systematic shift results to {output_dir}/systematic_shift_results.csv"
        )


def main():
    """Main function to run falsification and placebo tests."""
    print("🔬 FALSIFICATION AND PLACEBO TESTS")
    print("Validating event study methodology with identification tests")
    print("=" * 60)

    # Initialize analysis
    analysis = FalsificationPlaceboTests(
        estimation_window=250,
        event_window=(-5, 5),
        market_index="SPY",
        symbols=["XLE", "SPY", "QQQ", "EZU", "VGK"],
    )

    # Run falsification tests
    falsification_results = analysis.run_falsification_tests(min_severity=5.0)

    # Run placebo tests
    placebo_results = analysis.run_placebo_tests(n_iterations=1000, min_severity=5.0)

    # Run systematic shift tests
    systematic_shift_results = analysis.run_systematic_shift_tests(min_severity=5.0)

    # Save all results
    analysis.save_results()

    print("\n✅ All tests completed successfully!")
    print("Results saved to reports/ directory")

    return analysis


if __name__ == "__main__":
    main()
