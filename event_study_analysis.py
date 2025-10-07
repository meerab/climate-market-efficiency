#!/usr/bin/env python3
"""
Event Study Analysis for Climate-Market Risk Research
====================================================

This script implements a comprehensive event study analysis to examine
market reactions to extreme climate events. This is the recommended pivot
from the original ML prediction approach.

Research Question: "Do climate events cause significant abnormal returns?"
Hypothesis: Negative abnormal returns for energy sector (XLE) vs market (SPY)

Author: Research Assistant
Date: December 19, 2024
"""

import argparse
import os
import warnings
from typing import List, Optional

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats
from sklearn.linear_model import LinearRegression

warnings.filterwarnings("ignore")


class EventStudyAnalysis:
    """
    Comprehensive Event Study Analysis for Climate Events and Market Reactions.

    This class implements the standard event study methodology used in finance
    to examine how markets react to specific events (climate disasters).
    """

    def __init__(
        self,
        estimation_window: int = 250,
        event_window: tuple = (-5, 5),
        market_index: str = "SPY",
        symbols: Optional[List[str]] = None,
    ):
        """
        Initialize Event Study Analysis.

        Parameters:
        -----------
        estimation_window : int
            Number of trading days for market model estimation (default: 250)
        event_window : tuple
            Event window in days (start, end) relative to event date (default: -5 to +5)
        market_index : str
            Market index symbol for market model (default: 'SPY')
        """
        self.estimation_window = estimation_window
        self.event_window = event_window
        self.market_index = market_index
        self.symbols = symbols or ["XLE", "SPY", "QQQ"]

        # Storage for results
        self.storm_events = None
        self.market_data = None
        self.event_study_results = {}
        self.abnormal_returns = {}
        self.cumulative_abnormal_returns = {}

    def load_data(self):
        """Load storm events and market data with comprehensive error handling."""
        print("=== LOADING DATA FOR EVENT STUDY ===")

        try:
            # Load storm events data (prefer combined US+EU if available)
            try:
                self.storm_events = pd.read_csv("data/raw/all_storm_events.csv")
                print(
                    f"✓ Loaded {len(self.storm_events)} storm events from combined US+EU dataset"
                )
            except FileNotFoundError:
                # Fall back to extended/noaa datasets
                try:
                    self.storm_events = pd.read_csv(
                        "data/raw/noaa_storm_events_extended.csv"
                    )
                    print(
                        f"✓ Loaded {len(self.storm_events)} storm events from extended dataset"
                    )
                except FileNotFoundError:
                    try:
                        self.storm_events = pd.read_csv(
                            "data/raw/noaa_storm_events.csv"
                        )
                        print(
                            f"✓ Loaded {len(self.storm_events)} storm events from original dataset"
                        )
                    except FileNotFoundError:
                        raise FileNotFoundError(
                            "No storm events data found. Please ensure data files exist in data/raw/"
                        )

            # Load market data
            try:
                self.market_data = pd.read_csv("data/raw/market_data.csv")
                print(f"✓ Loaded {len(self.market_data)} market observations")
            except FileNotFoundError:
                raise FileNotFoundError(
                    "Market data not found. Please ensure market_data.csv exists in data/raw/"
                )

            # Validate data structure
            if self.storm_events.empty:
                raise ValueError("Storm events data is empty")
            if self.market_data.empty:
                raise ValueError("Market data is empty")

            # Convert dates and handle timezone issues
            try:
                self.storm_events["date"] = pd.to_datetime(self.storm_events["date"])
                self.market_data["date"] = pd.to_datetime(
                    self.market_data["date"], utc=True
                ).dt.tz_localize(None)
            except Exception as e:
                raise ValueError(f"Error processing dates: {str(e)}")

            # Filter for configured symbols
            key_symbols = self.symbols
            original_count = len(self.market_data)
            self.market_data = self.market_data[
                self.market_data["symbol"].isin(key_symbols)
            ]

            if len(self.market_data) == 0:
                raise ValueError(f"No data found for required symbols: {key_symbols}")

            print(
                f"✓ Market data filtered to {len(self.market_data)} observations for {key_symbols}"
            )
            print(
                f"  Date range: {self.market_data['date'].min()} to {self.market_data['date'].max()}"
            )

            return self.storm_events, self.market_data

        except Exception as e:
            print(f"❌ Error loading data: {str(e)}")
            raise

    def prepare_market_data(self):
        """Prepare market data for event study analysis."""
        print("\n=== PREPARING MARKET DATA ===")

        # Pivot market data to have symbols as columns
        market_pivot = self.market_data.pivot_table(
            index="date", columns="symbol", values=["close", "returns"], aggfunc="last"
        )

        # Flatten column names
        market_pivot.columns = [f"{col[1]}_{col[0]}" for col in market_pivot.columns]
        market_pivot = market_pivot.reset_index()

        # Ensure date column is timezone-naive
        market_pivot["date"] = pd.to_datetime(market_pivot["date"]).dt.tz_localize(None)

        # Calculate daily returns if not present
        for symbol in self.symbols:
            close_col = f"{symbol}_close"
            returns_col = f"{symbol}_returns"

            if returns_col not in market_pivot.columns:
                market_pivot[returns_col] = market_pivot[close_col].pct_change()

        # Remove rows with missing returns for selected symbols
        drop_subset = [
            f"{s}_returns"
            for s in self.symbols
            if f"{s}_returns" in market_pivot.columns
        ]
        if drop_subset:
            market_pivot = market_pivot.dropna(subset=drop_subset)

        print(f"✓ Prepared market data: {len(market_pivot)} trading days")
        print(f"  Columns: {market_pivot.columns.tolist()}")

        self.market_data_processed = market_pivot
        return market_pivot

    def identify_events(self, min_severity=5.0):
        """
        Identify significant climate events for analysis.

        Parameters:
        -----------
        min_severity : float
            Minimum severity score to include event (default: 5.0)
        """
        print(f"\n=== IDENTIFYING SIGNIFICANT EVENTS (severity >= {min_severity}) ===")

        # Filter for significant events
        significant_events = self.storm_events[
            self.storm_events["severity_score"] >= min_severity
        ].copy()

        # Sort by severity
        significant_events = significant_events.sort_values(
            "severity_score", ascending=False
        )

        print(f"✓ Found {len(significant_events)} significant events")
        print(
            f"  Severity range: {significant_events['severity_score'].min():.2f} to {significant_events['severity_score'].max():.2f}"
        )

        # Show top events
        print("\nTop 10 most severe events:")
        top_events = significant_events.head(10)[
            ["date", "event_type", "severity_score", "total_damage"]
        ]
        print(top_events.to_string(index=False))

        self.significant_events = significant_events
        return significant_events

    def estimate_market_model(self, symbol, event_date):
        """
        Estimate market model for a given symbol and event date.

        Parameters:
        -----------
        symbol : str
            Stock symbol (XLE, SPY, QQQ)
        event_date : pd.Timestamp
            Date of the climate event

        Returns:
        --------
        dict : Market model parameters and statistics
        """
        # Get estimation period (before event)
        estimation_start = event_date - pd.Timedelta(days=self.estimation_window)
        estimation_end = event_date - pd.Timedelta(days=1)

        # Filter data for estimation period
        estimation_data = self.market_data_processed[
            (self.market_data_processed["date"] >= estimation_start)
            & (self.market_data_processed["date"] <= estimation_end)
        ].copy()

        if len(estimation_data) < 50:  # Need minimum observations
            return None

        # Prepare data for regression
        y = estimation_data[f"{symbol}_returns"].values
        X = estimation_data[f"{self.market_index}_returns"].values.reshape(-1, 1)

        # Remove NaN values
        mask = ~(np.isnan(y) | np.isnan(X.flatten()))
        y = y[mask]
        X = X[mask]

        if len(y) < 30:  # Need minimum observations after cleaning
            return None

        # Fit market model: R_i = α + β * R_m + ε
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
            "estimation_start": estimation_start,
            "estimation_end": estimation_end,
        }

    def calculate_abnormal_returns(self, symbol, event_date, market_model):
        """
        Calculate abnormal returns for event window.

        Parameters:
        -----------
        symbol : str
            Stock symbol
        event_date : pd.Timestamp
            Date of the climate event
        market_model : dict
            Market model parameters

        Returns:
        --------
        pd.DataFrame : Abnormal returns for event window
        """
        if market_model is None:
            return None

        # Define event window
        event_start = event_date + pd.Timedelta(days=self.event_window[0])
        event_end = event_date + pd.Timedelta(days=self.event_window[1])

        # Get market returns for event window
        event_data = self.market_data_processed[
            (self.market_data_processed["date"] >= event_start)
            & (self.market_data_processed["date"] <= event_end)
        ].copy()

        if len(event_data) == 0:
            return None

        # Calculate expected returns using market model
        market_returns = event_data[f"{self.market_index}_returns"].values
        expected_returns = market_model["alpha"] + market_model["beta"] * market_returns

        # Calculate actual returns
        actual_returns = event_data[f"{symbol}_returns"].values

        # Calculate abnormal returns: AR = R_actual - R_expected
        abnormal_returns = actual_returns - expected_returns

        # Create results DataFrame
        results = pd.DataFrame(
            {
                "date": event_data["date"],
                "actual_return": actual_returns,
                "expected_return": expected_returns,
                "abnormal_return": abnormal_returns,
                "market_return": market_returns,
            }
        )

        # Add relative day column
        results["relative_day"] = (results["date"] - event_date).dt.days

        return results

    def run_event_study(self, symbol, min_severity=5.0):
        """
        Run complete event study for a given symbol.

        Parameters:
        -----------
        symbol : str
            Stock symbol to analyze
        min_severity : float
            Minimum severity score for events

        Returns:
        --------
        dict : Complete event study results
        """
        print(f"\n=== RUNNING EVENT STUDY FOR {symbol} ===")

        # Get significant events
        events = self.identify_events(min_severity)

        all_abnormal_returns = []
        market_models = {}

        for idx, event in events.iterrows():
            event_date = event["date"]
            severity = event["severity_score"]
            event_type = event["event_type"]

            print(
                f"  Processing event: {event_date.strftime('%Y-%m-%d')} ({event_type}, severity: {severity:.2f})"
            )

            # Estimate market model
            market_model = self.estimate_market_model(symbol, event_date)

            if market_model is None:
                print(f"    ⚠ Skipping - insufficient data for market model")
                continue

            # Calculate abnormal returns
            abnormal_returns = self.calculate_abnormal_returns(
                symbol, event_date, market_model
            )

            if abnormal_returns is None:
                print(f"    ⚠ Skipping - no data in event window")
                continue

            # Add event information
            abnormal_returns["event_date"] = event_date
            abnormal_returns["severity_score"] = severity
            abnormal_returns["event_type"] = event_type

            all_abnormal_returns.append(abnormal_returns)
            market_models[event_date] = market_model

            print(
                f"    ✓ Event window: {len(abnormal_returns)} days, Market model R²: {market_model['r_squared']:.3f}"
            )

        if not all_abnormal_returns:
            print(f"❌ No valid events found for {symbol}")
            return None

        # Combine all abnormal returns
        combined_ar = pd.concat(all_abnormal_returns, ignore_index=True)

        # Calculate statistics by relative day
        daily_stats = (
            combined_ar.groupby("relative_day")
            .agg(
                {
                    "abnormal_return": ["mean", "std", "count"],
                    "actual_return": "mean",
                    "expected_return": "mean",
                    "market_return": "mean",
                }
            )
            .round(6)
        )

        # Flatten column names
        daily_stats.columns = ["_".join(col).strip() for col in daily_stats.columns]
        daily_stats = daily_stats.reset_index()

        # Calculate cumulative abnormal returns
        daily_stats["cumulative_abnormal_return"] = daily_stats[
            "abnormal_return_mean"
        ].cumsum()

        # Calculate t-statistics
        daily_stats["t_statistic"] = daily_stats["abnormal_return_mean"] / (
            daily_stats["abnormal_return_std"]
            / np.sqrt(daily_stats["abnormal_return_count"])
        )

        # Calculate p-values
        daily_stats["p_value"] = 2 * (
            1
            - stats.t.cdf(
                np.abs(daily_stats["t_statistic"]),
                daily_stats["abnormal_return_count"] - 1,
            )
        )

        # Store results
        results = {
            "symbol": symbol,
            "n_events": len(events),
            "valid_events": len(all_abnormal_returns),
            "daily_stats": daily_stats,
            "all_abnormal_returns": combined_ar,
            "market_models": market_models,
        }

        print(f"✓ Event study completed for {symbol}")
        print(f"  Valid events: {len(all_abnormal_returns)}/{len(events)}")
        print(f"  Event window: {self.event_window[0]} to {self.event_window[1]} days")

        return results

    def analyze_sector_differences(self):
        """Compare event study results across sectors."""
        print("\n=== ANALYZING SECTOR DIFFERENCES ===")

        symbols = self.symbols
        sector_results = {}

        for symbol in symbols:
            print(f"\nAnalyzing {symbol}...")
            results = self.run_event_study(symbol, min_severity=5.0)
            if results:
                sector_results[symbol] = results

        # Compare results
        if len(sector_results) > 1:
            print("\n=== SECTOR COMPARISON ===")

            comparison_data = []
            for symbol, results in sector_results.items():
                # Get day 0 (event day) results
                day_0 = results["daily_stats"][
                    results["daily_stats"]["relative_day"] == 0
                ]
                if len(day_0) > 0:
                    comparison_data.append(
                        {
                            "symbol": symbol,
                            "abnormal_return": day_0["abnormal_return_mean"].iloc[0],
                            "t_statistic": day_0["t_statistic"].iloc[0],
                            "p_value": day_0["p_value"].iloc[0],
                            "n_events": results["valid_events"],
                        }
                    )

            comparison_df = pd.DataFrame(comparison_data)
            print(comparison_df.to_string(index=False))

            # Statistical test for sector differences
            if len(comparison_df) > 1:
                # ANOVA test for differences in abnormal returns
                sector_ar_data = []
                for symbol, results in sector_results.items():
                    day_0_data = results["all_abnormal_returns"][
                        results["all_abnormal_returns"]["relative_day"] == 0
                    ]["abnormal_return"].values
                    sector_ar_data.extend([(symbol, ar) for ar in day_0_data])

                sector_df = pd.DataFrame(
                    sector_ar_data, columns=["sector", "abnormal_return"]
                )

                # Perform ANOVA
                from scipy.stats import f_oneway

                sectors = sector_df["sector"].unique()
                sector_groups = [
                    sector_df[sector_df["sector"] == s]["abnormal_return"].values
                    for s in sectors
                ]

                f_stat, p_value = f_oneway(*sector_groups)
                print(f"\nANOVA Test for Sector Differences:")
                print(f"  F-statistic: {f_stat:.4f}")
                print(f"  P-value: {p_value:.4f}")
                print(f"  Significant difference: {'Yes' if p_value < 0.05 else 'No'}")

        return sector_results

    def create_visualizations(
        self,
        sector_results,
        title_suffix: str = "Combined",
        outfile: str = "reports/figures/event_study_analysis.png",
    ):
        """Create comprehensive visualizations for event study results with improved readability."""
        print("\n=== CREATING VISUALIZATIONS ===")

        # Improved styling
        try:
            import seaborn as _sns

            _sns.set_theme(style="whitegrid")
        except Exception:
            plt.style.use("default")
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        fig.suptitle(
            f"Event Study Analysis ({title_suffix})",
            fontsize=14,
            fontweight="bold",
        )

        # 1. Abnormal Returns by Day
        ax1 = axes[0, 0]
        for symbol, results in sector_results.items():
            daily_stats = results["daily_stats"]
            ax1.plot(
                daily_stats["relative_day"],
                daily_stats["abnormal_return_mean"],
                marker="o",
                label=f"{symbol}",
                linewidth=2.5,
                markersize=4,
            )
            ax1.fill_between(
                daily_stats["relative_day"],
                daily_stats["abnormal_return_mean"]
                - daily_stats["abnormal_return_std"],
                daily_stats["abnormal_return_mean"]
                + daily_stats["abnormal_return_std"],
                alpha=0.15,
            )

        ax1.axhline(y=0, color="black", linestyle="--", alpha=0.5)
        ax1.axvline(x=0, color="red", linestyle="--", alpha=0.5, label="Event Day")
        ax1.set_xlabel("Days Relative to Event")
        ax1.set_ylabel("Abnormal Return")
        ax1.set_title("Abnormal Returns by Sector")
        ax1.legend(loc="upper left", bbox_to_anchor=(1.02, 1.0))
        ax1.grid(True, alpha=0.3)

        # 2. Cumulative Abnormal Returns
        ax2 = axes[0, 1]
        for symbol, results in sector_results.items():
            daily_stats = results["daily_stats"]
            ax2.plot(
                daily_stats["relative_day"],
                daily_stats["cumulative_abnormal_return"],
                marker="s",
                label=f"{symbol}",
                linewidth=2.5,
                markersize=4,
            )

        ax2.axhline(y=0, color="black", linestyle="--", alpha=0.5)
        ax2.axvline(x=0, color="red", linestyle="--", alpha=0.5, label="Event Day")
        ax2.set_xlabel("Days Relative to Event")
        ax2.set_ylabel("Cumulative Abnormal Return")
        ax2.set_title("Cumulative Abnormal Returns")
        ax2.legend(loc="upper left", bbox_to_anchor=(1.02, 1.0))
        ax2.grid(True, alpha=0.3)

        # 3. Event Day Abnormal Returns by Sector
        ax3 = axes[1, 0]
        event_day_data = []
        for symbol, results in sector_results.items():
            day_0 = results["daily_stats"][results["daily_stats"]["relative_day"] == 0]
            if len(day_0) > 0:
                event_day_data.append(
                    {
                        "sector": symbol,
                        "abnormal_return": day_0["abnormal_return_mean"].iloc[0],
                        "t_statistic": day_0["t_statistic"].iloc[0],
                        "p_value": day_0["p_value"].iloc[0],
                    }
                )

        if event_day_data:
            event_df = pd.DataFrame(event_day_data)
            colors = ["red" if p < 0.05 else "blue" for p in event_df["p_value"]]
            bars = ax3.bar(
                event_df["sector"], event_df["abnormal_return"], color=colors, alpha=0.8
            )
            ax3.axhline(y=0, color="black", linestyle="-", alpha=0.5)
            ax3.set_xlabel("Sector")
            ax3.set_ylabel("Event Day Abnormal Return")
            ax3.set_title(
                "Event Day Abnormal Returns by Sector\n(Red = Significant, Blue = Not Significant)"
            )
            ax3.grid(True, alpha=0.3)

            # Add significance indicators
            for i, (bar, p_val) in enumerate(zip(bars, event_df["p_value"])):
                if p_val < 0.05:
                    ax3.text(
                        bar.get_x() + bar.get_width() / 2,
                        bar.get_height() + 0.001,
                        "***",
                        ha="center",
                        va="bottom",
                        fontweight="bold",
                    )
                elif p_val < 0.10:
                    ax3.text(
                        bar.get_x() + bar.get_width() / 2,
                        bar.get_height() + 0.001,
                        "**",
                        ha="center",
                        va="bottom",
                        fontweight="bold",
                    )

        # 4. Severity vs Abnormal Returns
        ax4 = axes[1, 1]
        for symbol, results in sector_results.items():
            all_ar = results["all_abnormal_returns"]
            day_0_ar = all_ar[all_ar["relative_day"] == 0]
            if len(day_0_ar) > 0:
                ax4.scatter(
                    day_0_ar["severity_score"],
                    day_0_ar["abnormal_return"],
                    label=f"{symbol}",
                    alpha=0.4,
                    s=20,
                )

        ax4.axhline(y=0, color="black", linestyle="--", alpha=0.5)
        ax4.set_xlabel("Event Severity Score")
        ax4.set_ylabel("Event Day Abnormal Return")
        ax4.set_title("Event Severity vs Abnormal Returns")
        ax4.legend()
        ax4.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(outfile, dpi=300, bbox_inches="tight")
        plt.show()

        print(f"✓ Visualizations saved to {outfile}")

    def generate_report(self, sector_results):
        """Generate comprehensive event study report."""
        print("\n=== GENERATING EVENT STUDY REPORT ===")

        report = []
        report.append("# Event Study Analysis: Market Reactions to Climate Events")
        report.append("=" * 60)
        report.append("")
        report.append(f"**Analysis Date**: {pd.Timestamp.now().strftime('%Y-%m-%d')}")
        report.append(
            f"**Event Window**: {self.event_window[0]} to {self.event_window[1]} days"
        )
        report.append(f"**Estimation Window**: {self.estimation_window} days")
        report.append(f"**Market Index**: {self.market_index}")
        report.append("")

        # Executive Summary
        report.append("## Executive Summary")
        report.append("")

        total_events = len(self.significant_events)
        report.append(
            f"This event study analyzes market reactions to {total_events} significant climate events."
        )
        report.append("")

        # Results by sector
        for symbol, results in sector_results.items():
            report.append(
                f"### {symbol} (Energy Sector)" if symbol == "XLE" else f"### {symbol}"
            )
            report.append("")

            day_0 = results["daily_stats"][results["daily_stats"]["relative_day"] == 0]
            if len(day_0) > 0:
                ar = day_0["abnormal_return_mean"].iloc[0]
                t_stat = day_0["t_statistic"].iloc[0]
                p_val = day_0["p_value"].iloc[0]
                n_events = results["valid_events"]

                significance = "significant" if p_val < 0.05 else "not significant"
                direction = "negative" if ar < 0 else "positive"

                report.append(
                    f"- **Event Day Abnormal Return**: {ar:.4f} ({ar*100:.2f}%)"
                )
                report.append(
                    f"- **Statistical Significance**: {significance} (p = {p_val:.4f})"
                )
                report.append(f"- **Direction**: {direction} abnormal returns")
                report.append(f"- **Valid Events**: {n_events}")
                report.append("")

        # Key Findings
        report.append("## Key Findings")
        report.append("")

        # Find most significant results
        significant_results = []
        for symbol, results in sector_results.items():
            day_0 = results["daily_stats"][results["daily_stats"]["relative_day"] == 0]
            if len(day_0) > 0 and day_0["p_value"].iloc[0] < 0.05:
                significant_results.append(
                    {
                        "symbol": symbol,
                        "ar": day_0["abnormal_return_mean"].iloc[0],
                        "p_val": day_0["p_value"].iloc[0],
                    }
                )

        if significant_results:
            report.append("### Statistically Significant Results:")
            for result in significant_results:
                direction = "negative" if result["ar"] < 0 else "positive"
                report.append(
                    f"- **{result['symbol']}**: {direction} abnormal returns of {result['ar']:.4f} (p = {result['p_val']:.4f})"
                )
        else:
            report.append("### No statistically significant results found at 5% level.")

        report.append("")

        # Methodology
        report.append("## Methodology")
        report.append("")
        report.append("This analysis uses the standard event study methodology:")
        report.append("")
        report.append("1. **Market Model Estimation**: R_i = α + β * R_m + ε")
        report.append("2. **Abnormal Returns**: AR = R_actual - R_expected")
        report.append("3. **Statistical Testing**: t-tests for significance")
        report.append("4. **Cumulative Analysis**: CAR over event window")
        report.append("")

        # Save report
        report_text = "\n".join(report)
        with open("reports/event_study_report.md", "w") as f:
            f.write(report_text)

        print("✓ Event study report saved to reports/event_study_report.md")
        return report_text

    def run_complete_analysis(self):
        """Run the complete event study analysis."""
        print("🚀 STARTING COMPLETE EVENT STUDY ANALYSIS")
        print("=" * 50)

        # Load data
        self.load_data()
        self.prepare_market_data()

        # Run sector analysis
        sector_results = self.analyze_sector_differences()

        if not sector_results:
            print("❌ No valid results found. Check data quality.")
            return None

        # Create visualizations for combined
        os.makedirs("reports/figures", exist_ok=True)
        self.create_visualizations(
            sector_results,
            title_suffix="US+EU Combined",
            outfile="reports/figures/event_study_analysis_combined.png",
        )

        # Generate report
        report = self.generate_report(sector_results)

        # Write streamlined summary CSV for replication artifacts
        try:
            os.makedirs("data/processed", exist_ok=True)

            summary_rows = []
            for symbol, results in sector_results.items():
                day_0 = results["daily_stats"][
                    results["daily_stats"]["relative_day"] == 0
                ]
                if len(day_0) == 0:
                    continue
                summary_rows.append(
                    {
                        "symbol": symbol,
                        "abnormal_return": float(day_0["abnormal_return_mean"].iloc[0]),
                        "t_statistic": float(day_0["t_statistic"].iloc[0]),
                        "p_value": float(day_0["p_value"].iloc[0]),
                        "valid_events": int(results["valid_events"]),
                        "total_events": int(results["n_events"]),
                        "estimation_window": int(self.estimation_window),
                        "event_window_start": int(self.event_window[0]),
                        "event_window_end": int(self.event_window[1]),
                        "generated_at": pd.Timestamp.now().isoformat(),
                    }
                )

            if summary_rows:
                pd.DataFrame(summary_rows).to_csv(
                    "data/processed/streamlined_results_summary.csv", index=False
                )
                print(
                    "✓ Streamlined results saved to data/processed/streamlined_results_summary.csv"
                )
        except Exception as e:
            print(f"⚠ Could not write streamlined results summary: {e}")

        print("\n🎉 EVENT STUDY ANALYSIS COMPLETED!")
        print("=" * 50)
        print("📊 Results saved to:")
        print("  - reports/figures/event_study_analysis_combined.png")
        print("  - reports/event_study_report.md")
        print("\n📈 Key findings:")

        # Print key findings
        for symbol, results in sector_results.items():
            day_0 = results["daily_stats"][results["daily_stats"]["relative_day"] == 0]
            if len(day_0) > 0:
                ar = day_0["abnormal_return_mean"].iloc[0]
                p_val = day_0["p_value"].iloc[0]
                significance = "✓ Significant" if p_val < 0.05 else "✗ Not significant"
                direction = "negative" if ar < 0 else "positive"
                print(f"  - {symbol}: {direction} {ar:.4f} ({significance})")

        # Additionally generate separate US-only and EU-only visualizations
        try:
            # US-only
            us_runner = EventStudyAnalysis(
                estimation_window=self.estimation_window,
                event_window=self.event_window,
                market_index=self.market_index,
                symbols=[
                    s
                    for s in ["XLE", "SPY", "QQQ"]
                    if s in self.market_data["symbol"].unique()
                ],
            )
            us_runner.run_visual_only()

            # EU-only
            eu_runner = EventStudyAnalysis(
                estimation_window=self.estimation_window,
                event_window=self.event_window,
                market_index=self.market_index,
                symbols=[
                    s
                    for s in ["EZU", "VGK"]
                    if s in self.market_data["symbol"].unique()
                ],
            )
            eu_runner.run_visual_only(eu_mode=True)
        except Exception as e:
            print(f"⚠ Could not generate separate US/EU visualizations: {e}")

        return sector_results

    def run_visual_only(self, eu_mode: bool = False):
        # Load and prepare
        self.load_data()
        self.prepare_market_data()
        # Analyze
        results = self.analyze_sector_differences()
        if not results:
            return
        # Visualize only
        suffix = "EU-only" if eu_mode else "US-only"
        outfile = (
            "reports/figures/event_study_analysis_eu.png"
            if eu_mode
            else "reports/figures/event_study_analysis_us.png"
        )
        self.create_visualizations(results, title_suffix=suffix, outfile=outfile)


def main():
    """Main function to run event study analysis."""
    print("🔬 CLIMATE EVENT STUDY ANALYSIS")
    print("Research Question: Do climate events cause significant abnormal returns?")
    print("Hypothesis: Negative abnormal returns for energy sector (XLE)")
    print("=" * 60)

    # CLI for symbols/market index
    parser = argparse.ArgumentParser(description="Run climate event study analysis")
    parser.add_argument(
        "--symbols",
        type=str,
        default="XLE,SPY,QQQ",
        help="Comma-separated symbols (e.g., XLE,SPY,QQQ or EZU,VGK)",
    )
    parser.add_argument(
        "--market-index",
        dest="market_index",
        type=str,
        default="SPY",
        help="Market index symbol for market model (e.g., SPY or EZU)",
    )
    parser.add_argument(
        "--event-window",
        nargs=2,
        type=int,
        metavar=("START", "END"),
        default=[-5, 5],
        help="Event window start and end in days (default -5 5)",
    )
    parser.add_argument(
        "--estimation-window",
        dest="estimation_window",
        type=int,
        default=250,
        help="Estimation window length in trading days (default 250)",
    )
    args = parser.parse_args()

    event_window = (int(args.event_window[0]), int(args.event_window[1]))
    symbols = [s.strip() for s in args.symbols.split(",") if s.strip()]

    # Initialize event study
    event_study = EventStudyAnalysis(
        estimation_window=args.estimation_window,
        event_window=event_window,
        market_index=args.market_index,
        symbols=symbols,
    )

    # Run complete analysis
    results = event_study.run_complete_analysis()

    if results:
        print("\n✅ ANALYSIS SUCCESSFUL!")
        print("Your event study is ready for publication!")
        print("\nNext steps:")
        print("1. Review the generated report")
        print("2. Prepare for journal submission")
        print("3. Create presentation materials")
    else:
        print("\n❌ ANALYSIS FAILED!")
        print("Check data quality and try again.")


if __name__ == "__main__":
    main()
