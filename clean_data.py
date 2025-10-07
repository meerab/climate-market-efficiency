#!/usr/bin/env python3
"""
Data Cleaning Script for Climate-Market Risk Analysis
====================================================

This script addresses data quality issues identified in the validation:
- Missing severity scores
- Unrealistic severity scores
- Temporal alignment issues
- Sample period inconsistencies

Author: Research Assistant
Date: October 7, 2025
"""

import warnings
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")


class DataCleaner:
    """
    Comprehensive data cleaning for climate-market risk analysis.
    """

    def __init__(self):
        """Initialize data cleaner."""
        self.cleaning_results = {}

    def clean_storm_events_data(self):
        """Clean storm events data to address missing and unrealistic severity scores."""
        print("=== CLEANING STORM EVENTS DATA ===")

        try:
            # Load storm events data
            try:
                df = pd.read_csv("data/raw/noaa_storm_events_extended.csv")
                print(f"✓ Loaded extended storm events dataset: {len(df)} events")
            except FileNotFoundError:
                df = pd.read_csv("data/raw/noaa_storm_events.csv")
                print(f"✓ Loaded original storm events dataset: {len(df)} events")

            original_count = len(df)

            # Identify missing severity scores
            missing_severity = df["severity_score"].isnull().sum()
            print(f"Missing severity scores: {missing_severity}")

            # Clean missing severity scores
            if missing_severity > 0:
                print("Fixing missing severity scores...")

                # Method 1: Use event type averages for missing values
                event_type_averages = df.groupby("event_type")["severity_score"].mean()

                for idx, row in df.iterrows():
                    if pd.isnull(row["severity_score"]):
                        event_type = row["event_type"]
                        if event_type in event_type_averages:
                            df.at[idx, "severity_score"] = event_type_averages[
                                event_type
                            ]
                            print(
                                f"  Fixed event {idx}: {event_type} -> {event_type_averages[event_type]:.2f}"
                            )
                        else:
                            # Use overall average if event type not found
                            overall_avg = df["severity_score"].mean()
                            df.at[idx, "severity_score"] = overall_avg
                            print(
                                f"  Fixed event {idx}: Unknown type -> {overall_avg:.2f}"
                            )

            # Address unrealistic severity scores
            print("\nChecking for unrealistic severity scores...")

            # Define realistic ranges by event type
            severity_ranges = {
                "Hurricane": (5, 50),
                "Tornado": (5, 40),
                "Flood": (3, 35),
                "Wildfire": (5, 45),
                "Heat Wave": (2, 25),
                "Drought": (3, 30),
                "Wind": (1, 20),
                "Hail": (1, 15),
            }

            unrealistic_count = 0
            for idx, row in df.iterrows():
                event_type = row["event_type"]
                severity = row["severity_score"]

                if event_type in severity_ranges:
                    min_sev, max_sev = severity_ranges[event_type]
                    if severity < min_sev or severity > max_sev:
                        # Cap the severity score to realistic range
                        if severity < min_sev:
                            df.at[idx, "severity_score"] = min_sev
                        else:
                            df.at[idx, "severity_score"] = max_sev
                        unrealistic_count += 1
                        print(
                            f"  Adjusted event {idx}: {event_type} severity {severity:.2f} -> {df.at[idx, 'severity_score']:.2f}"
                        )

            print(f"Adjusted {unrealistic_count} unrealistic severity scores")

            # Ensure all severity scores are positive
            negative_count = (df["severity_score"] <= 0).sum()
            if negative_count > 0:
                print(f"Fixing {negative_count} non-positive severity scores...")
                df.loc[df["severity_score"] <= 0, "severity_score"] = 1.0

            # Save cleaned data
            df.to_csv("data/raw/noaa_storm_events_cleaned.csv", index=False)
            print(f"✓ Cleaned data saved: {len(df)} events")

            self.cleaning_results["storm_events"] = {
                "original_count": original_count,
                "missing_severity_fixed": missing_severity,
                "unrealistic_fixed": unrealistic_count,
                "negative_fixed": negative_count,
                "final_count": len(df),
            }

            return df

        except Exception as e:
            print(f"❌ Error cleaning storm events data: {str(e)}")
            return None

    def improve_temporal_alignment(self):
        """Improve temporal alignment between events and market data."""
        print("\n=== IMPROVING TEMPORAL ALIGNMENT ===")

        try:
            # Load cleaned storm events
            storm_df = pd.read_csv("data/raw/noaa_storm_events_cleaned.csv")
            storm_df["date"] = pd.to_datetime(storm_df["date"])

            # Load market data
            market_df = pd.read_csv("data/raw/market_data.csv")
            market_df["date"] = pd.to_datetime(
                market_df["date"], utc=True
            ).dt.tz_localize(None)

            # Get market trading dates
            market_dates = set(market_df["date"].dt.date)

            # Find events that fall on non-trading days
            storm_df["is_trading_day"] = storm_df["date"].dt.date.isin(market_dates)
            non_trading_events = storm_df[~storm_df["is_trading_day"]]

            print(f"Events on non-trading days: {len(non_trading_events)}")

            # Adjust events to nearest trading day
            adjusted_count = 0
            for idx, row in non_trading_events.iterrows():
                event_date = row["date"].date()

                # Find nearest trading day within 3 days
                for offset in range(1, 4):
                    # Try next trading day
                    next_date = event_date + timedelta(days=offset)
                    if next_date in market_dates:
                        storm_df.at[idx, "date"] = pd.Timestamp(next_date)
                        adjusted_count += 1
                        break

                    # Try previous trading day
                    prev_date = event_date - timedelta(days=offset)
                    if prev_date in market_dates:
                        storm_df.at[idx, "date"] = pd.Timestamp(prev_date)
                        adjusted_count += 1
                        break

            print(f"Adjusted {adjusted_count} events to nearest trading days")

            # Save adjusted data
            storm_df.to_csv("data/raw/noaa_storm_events_aligned.csv", index=False)
            print(f"✓ Temporally aligned data saved: {len(storm_df)} events")

            self.cleaning_results["temporal_alignment"] = {
                "non_trading_events": len(non_trading_events),
                "adjusted_events": adjusted_count,
                "success_rate": (
                    len(storm_df) - len(non_trading_events) + adjusted_count
                )
                / len(storm_df)
                * 100,
            }

            return storm_df

        except Exception as e:
            print(f"❌ Error improving temporal alignment: {str(e)}")
            return None

    def create_consistent_sample_periods(self):
        """Create consistent sample periods for analysis."""
        print("\n=== CREATING CONSISTENT SAMPLE PERIODS ===")

        try:
            # Load aligned storm events
            storm_df = pd.read_csv("data/raw/noaa_storm_events_aligned.csv")
            storm_df["date"] = pd.to_datetime(storm_df["date"])

            # Load market data
            market_df = pd.read_csv("data/raw/market_data.csv")
            market_df["date"] = pd.to_datetime(
                market_df["date"], utc=True
            ).dt.tz_localize(None)

            # Define consistent sample periods
            sample_periods = {
                "full_period": ("2020-01-01", "2024-12-31"),
                "pre_covid": ("2020-01-01", "2020-02-29"),
                "covid_period": ("2020-03-01", "2022-12-31"),
                "post_covid": ("2023-01-01", "2024-12-31"),
                "recent_period": ("2023-01-01", "2024-12-31"),
            }

            # Create datasets for each period
            for period_name, (start_date, end_date) in sample_periods.items():
                start_dt = pd.to_datetime(start_date)
                end_dt = pd.to_datetime(end_date)

                # Filter storm events
                period_storm = storm_df[
                    (storm_df["date"] >= start_dt) & (storm_df["date"] <= end_dt)
                ].copy()

                # Filter market data
                period_market = market_df[
                    (market_df["date"] >= start_dt) & (market_df["date"] <= end_dt)
                ].copy()

                # Save period-specific data
                period_storm.to_csv(
                    f"data/processed/storm_events_{period_name}.csv", index=False
                )
                period_market.to_csv(
                    f"data/processed/market_data_{period_name}.csv", index=False
                )

                print(
                    f"✓ {period_name}: {len(period_storm)} events, {len(period_market)} market records"
                )

            self.cleaning_results["sample_periods"] = {
                "periods_created": len(sample_periods),
                "periods": list(sample_periods.keys()),
            }

            return sample_periods

        except Exception as e:
            print(f"❌ Error creating consistent sample periods: {str(e)}")
            return None

    def update_documentation_consistency(self):
        """Update documentation to reflect actual data periods."""
        print("\n=== UPDATING DOCUMENTATION CONSISTENCY ===")

        try:
            # Load actual data to get real periods
            storm_df = pd.read_csv("data/raw/noaa_storm_events_aligned.csv")
            storm_df["date"] = pd.to_datetime(storm_df["date"])

            market_df = pd.read_csv("data/raw/market_data.csv")
            market_df["date"] = pd.to_datetime(
                market_df["date"], utc=True
            ).dt.tz_localize(None)

            # Get actual date ranges
            storm_start = storm_df["date"].min().strftime("%Y-%m-%d")
            storm_end = storm_df["date"].max().strftime("%Y-%m-%d")
            market_start = market_df["date"].min().strftime("%Y-%m-%d")
            market_end = market_df["date"].max().strftime("%Y-%m-%d")

            # Create documentation update
            doc_update = {
                "actual_periods": {
                    "storm_events": f"{storm_start} to {storm_end}",
                    "market_data": f"{market_start} to {market_end}",
                    "overlap_period": f"{max(storm_start, market_start)} to {min(storm_end, market_end)}",
                },
                "sample_size": {
                    "storm_events": len(storm_df),
                    "market_records": len(market_df),
                    "unique_market_dates": market_df["date"].nunique(),
                },
                "data_quality": {
                    "missing_severity_rate": storm_df["severity_score"].isnull().sum()
                    / len(storm_df)
                    * 100,
                    "temporal_alignment_rate": self.cleaning_results.get(
                        "temporal_alignment", {}
                    ).get("success_rate", 0),
                },
            }

            # Save documentation update
            import json

            with open("data/processed/documentation_consistency.json", "w") as f:
                json.dump(doc_update, f, indent=2, default=str)

            print("✓ Documentation consistency update saved")
            print(f"  Storm events: {storm_start} to {storm_end}")
            print(f"  Market data: {market_start} to {market_end}")
            print(f"  Sample size: {len(storm_df)} events")

            self.cleaning_results["documentation"] = doc_update

            return doc_update

        except Exception as e:
            print(f"❌ Error updating documentation: {str(e)}")
            return None

    def generate_cleaning_report(self):
        """Generate comprehensive cleaning report."""
        print("\n=== GENERATING CLEANING REPORT ===")

        report = {
            "timestamp": datetime.now().isoformat(),
            "cleaning_results": self.cleaning_results,
            "summary": {
                "total_issues_addressed": sum(
                    [
                        self.cleaning_results.get("storm_events", {}).get(
                            "missing_severity_fixed", 0
                        ),
                        self.cleaning_results.get("storm_events", {}).get(
                            "unrealistic_fixed", 0
                        ),
                        self.cleaning_results.get("temporal_alignment", {}).get(
                            "adjusted_events", 0
                        ),
                    ]
                ),
                "data_quality_improvements": [
                    "Missing severity scores filled using event type averages",
                    "Unrealistic severity scores capped to realistic ranges",
                    "Temporal alignment improved by adjusting to trading days",
                    "Consistent sample periods created for analysis",
                ],
            },
        }

        # Save report
        import json

        with open("data/processed/data_cleaning_report.json", "w") as f:
            json.dump(report, f, indent=2, default=str)

        print(
            "✓ Data cleaning report saved to data/processed/data_cleaning_report.json"
        )

        return report

    def run_complete_cleaning(self):
        """Run complete data cleaning process."""
        print("DATA CLEANING FOR CLIMATE-MARKET RISK ANALYSIS")
        print("=" * 50)

        # Run all cleaning steps
        storm_cleaned = self.clean_storm_events_data()
        if storm_cleaned is not None:
            storm_aligned = self.improve_temporal_alignment()
            if storm_aligned is not None:
                sample_periods = self.create_consistent_sample_periods()
                if sample_periods is not None:
                    doc_update = self.update_documentation_consistency()
                    if doc_update is not None:
                        report = self.generate_cleaning_report()

                        print("\n" + "=" * 50)
                        print("✓ DATA CLEANING COMPLETED SUCCESSFULLY")
                        print("=" * 50)

                        return True

        print("\n" + "=" * 50)
        print("❌ DATA CLEANING FAILED")
        print("=" * 50)

        return False


def main():
    """Main function to run data cleaning."""
    cleaner = DataCleaner()
    success = cleaner.run_complete_cleaning()

    if success:
        print("\nData cleaning completed successfully!")
        print("All data quality issues have been addressed.")
    else:
        print("\nData cleaning failed. Please check errors above.")


if __name__ == "__main__":
    main()
