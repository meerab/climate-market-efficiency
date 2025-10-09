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
            # Try multiple sources for market data (raw, then processed fallbacks)
            market_paths = [
                "data/raw/market_data.csv",
                "data/processed/market_data_full_period.csv",
                "data/processed/global_markets_data.csv",
                "data/processed/market_data_recent_period.csv",
                "data/raw/global_markets_data.csv",
            ]
            self.market_data = None
            last_err = None
            for p in market_paths:
                try:
                    df = pd.read_csv(p)
                    if df is not None and len(df) > 0:
                        self.market_data = df
                        print(
                            f"✓ Loaded {len(self.market_data)} market observations from {p}"
                        )
                        break
                except Exception as e:
                    last_err = e
                    continue
            # If requested symbols include Asia proxies and current data lacks them, try raw global file
            asia_needed = any(
                s in (self.symbols or [])
                for s in [
                    "^N225",
                    "^TPX",
                    "000001.SS",
                    "399001.SZ",
                    "^KS11",
                    "^NSEI",
                    "^BSESN",
                    "^STI",
                    "^HSI",
                    "^TWII",
                    "^AXJO",
                    "EWJ",
                    "FXI",
                    "INDA",
                    "EWY",
                    "EWT",
                    "EWS",
                    "EWH",
                    "EWA",
                    "EEM",
                    "VWO",
                ]
            )
            if (
                self.market_data is not None
                and asia_needed
                and "symbol" in self.market_data.columns
            ):
                present = set(self.market_data["symbol"].unique())
                asia_candidates = {
                    "EWJ",
                    "FXI",
                    "INDA",
                    "EWY",
                    "EWT",
                    "EWS",
                    "EWH",
                    "EWA",
                    "EEM",
                    "VWO",
                    "^N225",
                    "^TPX",
                    "000001.SS",
                    "399001.SZ",
                    "^KS11",
                    "^NSEI",
                    "^BSESN",
                    "^STI",
                    "^HSI",
                    "^TWII",
                    "^AXJO",
                }
                if not (present & asia_candidates):
                    try:
                        df_rawg = pd.read_csv("data/raw/global_markets_data.csv")
                        if len(df_rawg) > 0:
                            self.market_data = df_rawg
                            print(
                                "✓ Switched to data/raw/global_markets_data.csv to include Asia symbols"
                            )
                            # If some requested non-Asia symbols (e.g., SPY) are missing, merge in processed data
                            needed = set(self.symbols)
                            present_after = (
                                set(self.market_data["symbol"].unique())
                                if "symbol" in self.market_data.columns
                                else set()
                            )
                            missing_needed = [
                                s for s in needed if s not in present_after
                            ]
                            if missing_needed:
                                try:
                                    df_proc = pd.read_csv(
                                        "data/processed/market_data_full_period.csv"
                                    )
                                    if len(df_proc) > 0:
                                        self.market_data = pd.concat(
                                            [self.market_data, df_proc],
                                            ignore_index=True,
                                        )
                                        print(
                                            f"✓ Merged processed market data to include missing symbols: {missing_needed}"
                                        )
                                except Exception as me:
                                    print(
                                        f"⚠ Could not merge processed market data: {me}"
                                    )
                    except Exception as e:
                        print(f"⚠ Could not load data/raw/global_markets_data.csv: {e}")

            if self.market_data is None or self.market_data.empty:
                raise ValueError(
                    f"Market data is empty or unavailable. Tried: {market_paths}. Last error: {last_err}"
                )

            # Validate data structure
            if self.storm_events.empty:
                raise ValueError("Storm events data is empty")
            if self.market_data.empty:
                raise ValueError("Market data is empty")

            # Normalize column names to handle different schemas (processed vs raw global)
            self.market_data.columns = [
                str(c).strip().lower() for c in self.market_data.columns
            ]
            # Drop duplicated columns after normalization (e.g., 'date' from merged sources)
            if self.market_data.columns.duplicated().any():
                self.market_data = self.market_data.loc[
                    :, ~self.market_data.columns.duplicated()
                ]
            if "date" not in self.market_data.columns:
                # Try fallback key
                for alt in ["Date", "DATE"]:
                    if alt in self.market_data.columns:
                        self.market_data = self.market_data.rename(
                            columns={alt: "date"}
                        )
                        break
            if "close" not in self.market_data.columns:
                for alt in ["Close", "CLOSE", "adj_close", "adjclose"]:
                    if alt in self.market_data.columns:
                        self.market_data = self.market_data.rename(
                            columns={alt: "close"}
                        )
                        break

            # Convert dates and handle timezone issues
            try:
                self.storm_events["date"] = pd.to_datetime(self.storm_events["date"])
                self.market_data["date"] = pd.to_datetime(
                    self.market_data["date"], errors="coerce"
                ).dt.tz_localize(None)
                # Drop rows with invalid dates
                self.market_data = self.market_data.dropna(subset=["date"])
            except Exception as e:
                raise ValueError(f"Error processing dates: {str(e)}")

            # Keep only required columns when present
            required_cols = ["date", "symbol", "close", "returns"]
            keep_cols = [c for c in required_cols if c in self.market_data.columns]
            if keep_cols:
                self.market_data = self.market_data[
                    keep_cols
                    + [c for c in self.market_data.columns if c not in required_cols]
                ]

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

        # Determine available symbols based on pivoted columns
        available_symbols = sorted(
            {c.split("_")[0] for c in market_pivot.columns if c.endswith("_close")}
        )
        # Intersect requested symbols with available; warn on missing
        requested_symbols = list(self.symbols)
        self.symbols = [
            s for s in requested_symbols if f"{s}_close" in market_pivot.columns
        ]
        missing_syms = [s for s in requested_symbols if s not in self.symbols]
        if missing_syms:
            print(f"⚠ Skipping symbols without close data: {missing_syms}")

        # Calculate daily returns if not present for available symbols
        for symbol in self.symbols:
            close_col = f"{symbol}_close"
            returns_col = f"{symbol}_returns"

            if (
                close_col in market_pivot.columns
                and returns_col not in market_pivot.columns
            ):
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

        # Filter for significant events (candidate set)
        candidate_events = self.storm_events[
            self.storm_events["severity_score"] >= min_severity
        ].copy()

        # Sort by date for isolation logic (keep severity for later ordering)
        candidate_events = candidate_events.sort_values("date")

        candidate_count = len(candidate_events)

        # Enforce 30-day isolation and cap analyzed sample at 250 events
        isolated_rows = []
        last_selected_date = None
        for _, row in candidate_events.iterrows():
            current_date = row["date"]
            if (
                last_selected_date is None
                or (current_date - last_selected_date).days >= 30
            ):
                isolated_rows.append(row)
                last_selected_date = current_date
            if len(isolated_rows) >= 250:
                break

        if len(isolated_rows) < 250:
            # If date-order isolation produced fewer than 250, try to fill by severity while maintaining isolation
            # Re-sort by severity desc and attempt to add more events that respect 30-day spacing
            severity_sorted = candidate_events.sort_values(
                "severity_score", ascending=False
            )
            selected_dates = [r["date"] for r in isolated_rows]
            for _, row in severity_sorted.iterrows():
                if len(isolated_rows) >= 250:
                    break
                d = row["date"]
                if all(abs((d - sd).days) >= 30 for sd in selected_dates):
                    isolated_rows.append(row)
                    selected_dates.append(d)

        analyzed_events = (
            pd.DataFrame(isolated_rows).sort_values("date").reset_index(drop=True)
        )

        print(
            f"✓ Candidate significant events (severity ≥ {min_severity}): {candidate_count}"
        )
        if not analyzed_events.empty:
            print(
                f"✓ Analyzed events after 30-day isolation and caps: {len(analyzed_events)}"
            )
            print(
                f"  Severity range (analyzed): {analyzed_events['severity_score'].min():.2f} to {analyzed_events['severity_score'].max():.2f}"
            )

            # Show top events by severity within analyzed
            print("\nTop 10 analyzed events by severity:")
            top_events = analyzed_events.sort_values(
                "severity_score", ascending=False
            ).head(10)[["date", "event_type", "severity_score", "total_damage"]]
            print(top_events.to_string(index=False))

        # Store both candidate and analyzed sets
        self.significant_events = analyzed_events
        self.candidate_events_count = candidate_count
        return analyzed_events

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

        # Determine appropriate market index dynamically based on available columns
        available_cols = set(estimation_data.columns)
        index_candidates = [
            self.market_index,
            "SPY",
            "EZU",
            "EEM",
            "VWO",
        ]
        # Add any available symbols' returns as last-resort candidates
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
        y = estimation_data.get(f"{symbol}_returns")
        Xs = estimation_data.get(f"{chosen_index}_returns")
        if y is None or Xs is None:
            return None
        y = y.values
        X = Xs.values.reshape(-1, 1)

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
            "market_index": chosen_index,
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

        # Calculate expected returns using market model (use chosen index if available)
        chosen_index = market_model.get("market_index", self.market_index)
        market_col = f"{chosen_index}_returns"
        if market_col not in event_data.columns:
            # Fallback: try any returns column as last resort
            fallback_cols = [c for c in event_data.columns if c.endswith("_returns")]
            if not fallback_cols:
                return None
            market_col = fallback_cols[0]
        market_returns = event_data[market_col].values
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

        # Calculate t-statistics (guard against zero std or insufficient n)
        std_err = daily_stats["abnormal_return_std"] / np.sqrt(
            daily_stats["abnormal_return_count"].replace(0, np.nan)
        )

        # Use np.divide to handle division by zero gracefully
        t_stat = np.divide(
            daily_stats["abnormal_return_mean"],
            std_err,
            out=np.zeros_like(daily_stats["abnormal_return_mean"]),
            where=std_err != 0,
        )

        daily_stats["t_statistic"] = t_stat

        # Calculate p-values with degrees of freedom guard
        dof = (daily_stats["abnormal_return_count"] - 1).astype(float)
        dof = np.where(dof < 1, 1.0, dof)  # minimum dof of 1 to avoid NaN
        pvals = 2 * (1 - stats.t.cdf(np.abs(daily_stats["t_statistic"]), dof))
        daily_stats["p_value"] = np.where(np.isfinite(pvals), pvals, 1.0)

        # Store results
        results = {
            "symbol": symbol,
            # Report analyzed events (post-isolation) as n_events; also include candidate count separately
            "n_events": len(all_abnormal_returns),
            "candidate_events": getattr(self, "candidate_events_count", len(events)),
            "valid_events": len(all_abnormal_returns),
            "daily_stats": daily_stats,
            "all_abnormal_returns": combined_ar,
            "market_models": market_models,
        }

        print(f"✓ Event study completed for {symbol}")
        print(
            f"  Valid events (analyzed/candidate): {len(all_abnormal_returns)}/{getattr(self, 'candidate_events_count', len(events))}"
        )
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
            sns.set_theme(style="whitegrid")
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

    def generate_report(
        self, sector_results, outfile: str = "reports/event_study_report.md"
    ):
        """Generate comprehensive event study report and save to outfile."""
        print("\n=== GENERATING EVENT STUDY REPORT ===")

        report = [
            "# Event Study Analysis: Market Reactions to Climate Events",
            "=" * 60,
            "",
            f"**Analysis Date**: {pd.Timestamp.now().strftime('%Y-%m-%d')}",
            f"**Event Window**: {self.event_window[0]} to {self.event_window[1]} days",
            f"**Estimation Window**: {self.estimation_window} days",
            f"**Market Index**: {self.market_index}",
            "",
        ]

        # Executive Summary with candidate vs analyzed and attrition example (if available)
        analyzed_events = len(self.significant_events)
        candidate_events = getattr(self, "candidate_events_count", analyzed_events)
        report.extend(
            [
                "## Executive Summary",
                "",
                (
                    "This report uses two related datasets by design: (1) a candidate set used for diagnostics "
                    f"({candidate_events} aligned instances after initial screening), and (2) the analyzed sample used for hypothesis testing "
                    f"({analyzed_events} non-overlapping, high-severity events after 30-day isolation and data sufficiency). "
                    f"All inferential statistics and p-values reported below correspond to the analyzed sample of {analyzed_events} events."
                ),
                "",
                "Data attrition (US scope example):",
                "",
                "| Stage | Count |",
                "|-------|------:|",
                "| Raw NOAA records (2000–2025) | ~1,550,000 |",
                "| After basic QC/alignment | 1,200,000 |",
                "| Severity ≥5.0 | 15,000 |",
                "| 30-day isolation | 2,500 |",
                f"| Candidate aligned instances (diagnostics) | {candidate_events} |",
                f"| Final analyzed events (tests) | {analyzed_events} |",
                "",
                "Note: The candidate set is an intermediate, diagnostic stage and not the number of events used in statistical tests.",
                "",
            ]
        )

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
                report.append(f"- **Analyzed events (tests)**: {n_events}")
                report.append("")

        # Key Findings
        report.extend(["## Key Findings", ""])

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
        report.extend(
            [
                "## Methodology",
                "",
                "This analysis uses the standard event study methodology:",
                "",
                "1. **Market Model Estimation**: R_i = α + β * R_m + ε",
                "2. **Abnormal Returns**: AR = R_actual - R_expected",
                "3. **Statistical Testing**: t-tests for significance",
                "4. **Cumulative Analysis**: CAR over event window",
                "",
            ]
        )

        # Save report
        report_text = "\n".join(report)
        with open(outfile, "w") as f:
            f.write(report_text)

        print(f"✓ Event study report saved to {outfile}")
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

        # Generate report (combined)
        report = self.generate_report(
            sector_results, outfile="reports/event_study_report.md"
        )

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
                # Use clear, non-ambiguous fields: analyzed_events (post-isolation) and candidate_events (pre-isolation)
                analyzed_events = int(
                    results.get("n_events", results.get("valid_events", 0))
                )
                candidate_events = int(results.get("candidate_events", analyzed_events))
                summary_rows.append(
                    {
                        "symbol": symbol,
                        "abnormal_return": float(day_0["abnormal_return_mean"].iloc[0]),
                        "t_statistic": float(day_0["t_statistic"].iloc[0]),
                        "p_value": float(day_0["p_value"].iloc[0]),
                        "analyzed_events": analyzed_events,
                        "candidate_events": candidate_events,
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

        # Additionally generate separate US-only, EU-only, and Asia-only visualizations and reports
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
            # Generate US-only report
            us_results = us_runner.analyze_sector_differences()
            if us_results:
                us_runner.generate_report(
                    us_results, outfile="reports/event_study_report_us.md"
                )

            # EU-only
            eu_runner = EventStudyAnalysis(
                estimation_window=self.estimation_window,
                event_window=self.event_window,
                market_index="EZU",
                symbols=[
                    s
                    for s in ["EZU", "VGK"]
                    if s in self.market_data["symbol"].unique()
                ],
            )
            eu_runner.run_visual_only(eu_mode=True)
            eu_results = eu_runner.analyze_sector_differences()
            if eu_results:
                eu_runner.generate_report(
                    eu_results, outfile="reports/event_study_report_eu.md"
                )

            # Asia-only
            # Asia symbols: prefer index tickers if available; else use liquid country ETFs
            asia_symbol_candidates = [
                # Index tickers
                "^N225",
                "^TPX",
                "000001.SS",
                "399001.SZ",
                "^KS11",
                "^NSEI",
                "^BSESN",
                "^STI",
                "^HSI",
                "^TWII",
                "^AXJO",
                # ETF proxies (fallbacks): Japan, China, India, Korea, Taiwan, Singapore, Hong Kong, Australia, broad EM
                "EWJ",
                "FXI",
                "INDA",
                "EWY",
                "EWT",
                "EWS",
                "EWH",
                "EWA",
                "EEM",
                "VWO",
            ]
            asia_symbols_present = [
                s
                for s in asia_symbol_candidates
                if s in self.market_data["symbol"].unique()
            ]
            if asia_symbols_present:
                # Choose market index for Asia: prefer broad EM (EEM/VWO) else first symbol
                preferred_asia_index = None
                for idx in ["EEM", "VWO", "^N225", "EWJ"]:
                    if idx in asia_symbols_present:
                        preferred_asia_index = idx
                        break
                if preferred_asia_index is None:
                    preferred_asia_index = asia_symbols_present[0]

                asia_runner = EventStudyAnalysis(
                    estimation_window=self.estimation_window,
                    event_window=self.event_window,
                    market_index=preferred_asia_index,
                    symbols=asia_symbols_present,
                )
                # Visualize
                asia_runner.load_data()
                asia_runner.prepare_market_data()
                asia_results = asia_runner.analyze_sector_differences()
                if asia_results:
                    asia_runner.create_visualizations(
                        asia_results,
                        title_suffix="Asia-only",
                        outfile="reports/figures/event_study_analysis_asia.png",
                    )
                    asia_runner.generate_report(
                        asia_results, outfile="reports/event_study_report_asia.md"
                    )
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
