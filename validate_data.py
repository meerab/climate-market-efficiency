#!/usr/bin/env python3
"""
Data Validation Script for Climate-Market Risk Analysis
======================================================

This script performs comprehensive data validation for the climate-market
risk analysis project, ensuring data quality and consistency.

Author: Research Assistant
Date: October 7, 2025
"""

import os
import sys
import warnings
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")


class DataValidator:
    """
    Comprehensive data validation for climate-market risk analysis.
    """

    def __init__(self):
        """Initialize data validator."""
        self.validation_results = {}
        self.errors = []
        self.warnings = []

    def validate_file_structure(self):
        """Validate that all required files exist."""
        print("=== VALIDATING FILE STRUCTURE ===")

        required_files = [
            "data/raw/noaa_storm_events.csv",
            "data/raw/market_data.csv",
            "data/raw/nasa_climate_data.csv",
            "data/raw/gdelt_news_data.csv",
        ]

        optional_files = [
            "data/raw/noaa_storm_events_extended.csv",
            "data/raw/extended_market_data.csv",
            "data/raw/extended_all_events.csv",
        ]

        missing_required = []
        missing_optional = []

        for file_path in required_files:
            if not os.path.exists(file_path):
                missing_required.append(file_path)
            else:
                print(f"✓ {file_path}")

        for file_path in optional_files:
            if not os.path.exists(file_path):
                missing_optional.append(file_path)
            else:
                print(f"✓ {file_path} (optional)")

        if missing_required:
            error_msg = f"Missing required files: {missing_required}"
            self.errors.append(error_msg)
            print(f"❌ {error_msg}")

        if missing_optional:
            warning_msg = f"Missing optional files: {missing_optional}"
            self.warnings.append(warning_msg)
            print(f"⚠ {warning_msg}")

        self.validation_results["file_structure"] = {
            "missing_required": missing_required,
            "missing_optional": missing_optional,
            "status": "PASS" if not missing_required else "FAIL",
        }

        return len(missing_required) == 0

    def validate_storm_events_data(self):
        """Validate storm events data quality."""
        print("\n=== VALIDATING STORM EVENTS DATA ===")

        try:
            # Try extended dataset first
            try:
                df = pd.read_csv("data/raw/noaa_storm_events_aligned.csv")
                print("✓ Using cleaned and aligned storm events dataset")
            except FileNotFoundError:
                try:
                    df = pd.read_csv("data/raw/noaa_storm_events_extended.csv")
                    print("✓ Using extended storm events dataset")
                except FileNotFoundError:
                    df = pd.read_csv("data/raw/noaa_storm_events.csv")
                    print("✓ Using original storm events dataset")

            # Basic structure validation
            required_columns = ["date", "event_type", "severity_score"]
            missing_columns = [col for col in required_columns if col not in df.columns]

            if missing_columns:
                error_msg = f"Missing required columns: {missing_columns}"
                self.errors.append(error_msg)
                print(f"❌ {error_msg}")
                return False

            # Data quality checks
            issues = []

            # Check for missing values
            missing_counts = df[required_columns].isnull().sum()
            for col, count in missing_counts.items():
                if count > 0:
                    issues.append(f"{col}: {count} missing values")

            # Check date format
            try:
                df["date"] = pd.to_datetime(df["date"])
                date_range = f"{df['date'].min()} to {df['date'].max()}"
                print(f"✓ Date range: {date_range}")
            except Exception as e:
                issues.append(f"Date parsing error: {str(e)}")

            # Check severity scores
            if "severity_score" in df.columns:
                severity_stats = df["severity_score"].describe()
                if severity_stats["min"] < 0:
                    issues.append("Negative severity scores found")
                if severity_stats["max"] > 100:
                    issues.append("Unrealistically high severity scores found")

            # Check event types
            if "event_type" in df.columns:
                unique_types = df["event_type"].nunique()
                print(f"✓ Event types: {unique_types} unique types")

            if issues:
                for issue in issues:
                    self.warnings.append(f"Storm events: {issue}")
                    print(f"⚠ {issue}")

            self.validation_results["storm_events"] = {
                "rows": len(df),
                "columns": len(df.columns),
                "missing_values": missing_counts.to_dict(),
                "issues": issues,
                "status": "PASS" if not issues else "WARN",
            }

            return True

        except Exception as e:
            error_msg = f"Error validating storm events data: {str(e)}"
            self.errors.append(error_msg)
            print(f"❌ {error_msg}")
            return False

    def validate_market_data(self):
        """Validate market data quality."""
        print("\n=== VALIDATING MARKET DATA ===")

        try:
            df = pd.read_csv("data/raw/market_data.csv")

            # Handle malformed market data with duplicate columns
            if "close" in df.columns:
                # Check if we have multiple close columns (malformed data)
                close_cols = [col for col in df.columns if col.startswith("close")]
                if len(close_cols) > 1:
                    print(
                        f"⚠ Found {len(close_cols)} 'close' columns - using first one"
                    )
                    # Use the first close column and drop others
                    df = df.drop(columns=close_cols[1:])
                    df = df.rename(columns={close_cols[0]: "close"})

            # Basic structure validation
            required_columns = ["date", "symbol", "close"]
            missing_columns = [col for col in required_columns if col not in df.columns]

            if missing_columns:
                error_msg = f"Missing required columns: {missing_columns}"
                self.errors.append(error_msg)
                print(f"❌ {error_msg}")
                return False

            # Data quality checks
            issues = []

            # Check for missing values
            missing_counts = df[required_columns].isnull().sum()
            for col, count in missing_counts.items():
                if count > 0:
                    issues.append(f"{col}: {count} missing values")

            # Check date format
            try:
                df["date"] = pd.to_datetime(df["date"])
                date_range = f"{df['date'].min()} to {df['date'].max()}"
                print(f"✓ Date range: {date_range}")
            except Exception as e:
                issues.append(f"Date parsing error: {str(e)}")

            # Check symbols
            if "symbol" in df.columns:
                unique_symbols = df["symbol"].unique()
                print(f"✓ Symbols: {len(unique_symbols)} unique symbols")
                print(f"  Symbols: {list(unique_symbols)}")

            # Check price data
            if "close" in df.columns:
                # Handle potential issues with price data
                try:
                    price_stats = df["close"].describe()
                    if price_stats["min"] <= 0:
                        issues.append("Non-positive prices found")
                    if price_stats["max"] > 10000:
                        issues.append("Unrealistically high prices found")
                except Exception as e:
                    issues.append(f"Price data analysis error: {str(e)}")

            # Check for duplicate records
            duplicates = df.duplicated().sum()
            if duplicates > 0:
                issues.append(f"{duplicates} duplicate records found")

            if issues:
                for issue in issues:
                    self.warnings.append(f"Market data: {issue}")
                    print(f"⚠ {issue}")

            self.validation_results["market_data"] = {
                "rows": len(df),
                "columns": len(df.columns),
                "symbols": len(unique_symbols) if "symbol" in df.columns else 0,
                "missing_values": missing_counts.to_dict(),
                "duplicates": duplicates,
                "issues": issues,
                "status": "PASS" if not issues else "WARN",
            }

            return True

        except Exception as e:
            error_msg = f"Error validating market data: {str(e)}"
            self.errors.append(error_msg)
            print(f"❌ {error_msg}")
            return False

    def validate_data_consistency(self):
        """Validate consistency between datasets."""
        print("\n=== VALIDATING DATA CONSISTENCY ===")

        try:
            # Load datasets
            try:
                storm_df = pd.read_csv("data/raw/noaa_storm_events_extended.csv")
            except FileNotFoundError:
                storm_df = pd.read_csv("data/raw/noaa_storm_events.csv")

            market_df = pd.read_csv("data/raw/market_data.csv")

            # Convert dates
            storm_df["date"] = pd.to_datetime(storm_df["date"])
            market_df["date"] = pd.to_datetime(
                market_df["date"], utc=True
            ).dt.tz_localize(None)

            # Check date overlap
            storm_min, storm_max = storm_df["date"].min(), storm_df["date"].max()
            market_min, market_max = market_df["date"].min(), market_df["date"].max()

            overlap_start = max(storm_min, market_min)
            overlap_end = min(storm_max, market_max)

            if overlap_start > overlap_end:
                error_msg = "No date overlap between storm events and market data"
                self.errors.append(error_msg)
                print(f"❌ {error_msg}")
                return False

            overlap_days = (overlap_end - overlap_start).days
            print(f"✓ Date overlap: {overlap_days} days")
            print(f"  Storm events: {storm_min.date()} to {storm_max.date()}")
            print(f"  Market data: {market_min.date()} to {market_max.date()}")

            # Check for events during market hours
            storm_in_market_period = storm_df[
                (storm_df["date"] >= market_min) & (storm_df["date"] <= market_max)
            ]

            print(f"✓ Events during market period: {len(storm_in_market_period)}")

            self.validation_results["data_consistency"] = {
                "overlap_days": overlap_days,
                "storm_period": f"{storm_min.date()} to {storm_max.date()}",
                "market_period": f"{market_min.date()} to {market_max.date()}",
                "events_in_market_period": len(storm_in_market_period),
                "status": "PASS",
            }

            return True

        except Exception as e:
            error_msg = f"Error validating data consistency: {str(e)}"
            self.errors.append(error_msg)
            print(f"❌ {error_msg}")
            return False

    def validate_extended_data(self):
        """Validate extended datasets if they exist."""
        print("\n=== VALIDATING EXTENDED DATA ===")

        extended_files = [
            "data/raw/extended_market_data.csv",
            "data/raw/extended_all_events.csv",
        ]

        for file_path in extended_files:
            if os.path.exists(file_path):
                try:
                    df = pd.read_csv(file_path)
                    print(f"✓ {file_path}: {len(df)} records")

                    # Basic validation
                    if df.empty:
                        self.warnings.append(f"{file_path} is empty")
                        print(f"⚠ {file_path} is empty")

                    # Check for required columns based on file type
                    if "extended_market_data" in file_path:
                        required_cols = ["date", "symbol", "close"]
                    elif "extended_all_events" in file_path:
                        required_cols = ["date", "event_type", "severity_score"]
                    else:
                        required_cols = []

                    missing_cols = [
                        col for col in required_cols if col not in df.columns
                    ]
                    if missing_cols:
                        self.warnings.append(
                            f"{file_path} missing columns: {missing_cols}"
                        )
                        print(f"⚠ {file_path} missing columns: {missing_cols}")

                except Exception as e:
                    self.warnings.append(f"Error reading {file_path}: {str(e)}")
                    print(f"⚠ Error reading {file_path}: {str(e)}")
            else:
                print(f"⚠ {file_path} not found (optional)")

    def generate_validation_report(self):
        """Generate comprehensive validation report."""
        print("\n=== VALIDATION REPORT ===")

        total_errors = len(self.errors)
        total_warnings = len(self.warnings)

        print(f"Total Errors: {total_errors}")
        print(f"Total Warnings: {total_warnings}")

        if total_errors == 0:
            print("✓ Data validation PASSED")
            status = "PASS"
        else:
            print("❌ Data validation FAILED")
            status = "FAIL"

        # Save report
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "total_errors": total_errors,
            "total_warnings": total_warnings,
            "errors": self.errors,
            "warnings": self.warnings,
            "validation_results": self.validation_results,
        }

        # Save to file
        import json

        with open("data/processed/validation_report.json", "w") as f:
            json.dump(report, f, indent=2, default=str)

        print(f"✓ Validation report saved to data/processed/validation_report.json")

        return status == "PASS"

    def run_full_validation(self):
        """Run complete data validation."""
        print("DATA VALIDATION FOR CLIMATE-MARKET RISK ANALYSIS")
        print("=" * 50)

        # Run all validation checks
        file_check = self.validate_file_structure()
        storm_check = self.validate_storm_events_data()
        market_check = self.validate_market_data()
        consistency_check = self.validate_data_consistency()
        self.validate_extended_data()

        # Generate final report
        final_status = self.generate_validation_report()

        print("\n" + "=" * 50)
        if final_status:
            print("✓ DATA VALIDATION COMPLETED SUCCESSFULLY")
        else:
            print("❌ DATA VALIDATION FAILED - CHECK ERRORS ABOVE")

        return final_status


def main():
    """Main function to run data validation."""
    validator = DataValidator()
    success = validator.run_full_validation()

    if success:
        print("\nData is ready for analysis!")
        sys.exit(0)
    else:
        print("\nData validation failed. Please fix errors before proceeding.")
        sys.exit(1)


if __name__ == "__main__":
    main()
