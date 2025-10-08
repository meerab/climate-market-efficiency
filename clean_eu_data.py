#!/usr/bin/env python3
"""
EU Data Cleaning and Timeline Regeneration
==========================================

This script addresses the EU data quality issues identified:
1. Removes artificial aggregation patterns (events on first day of month)
2. Cleans duplicate dates and suspicious patterns
3. Regenerates realistic timeline figures
4. Creates data quality report

Author: Research Assistant
Date: January 2025
"""

import warnings
from datetime import datetime

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

warnings.filterwarnings("ignore")


def clean_eu_data(eu_storm_events):
    """
    Clean EU storm events data by removing artificial aggregation patterns.

    Issues identified:
    - 21.2% of events occur on first day of month (artificial aggregation)
    - 53 events on January 1st (suspicious pattern)
    - 209 dates with multiple events (potential aggregation)
    """
    print("=== CLEANING EU DATA ===")
    print(f"Original EU events: {len(eu_storm_events)}")

    # Create a copy for cleaning
    cleaned_data = eu_storm_events.copy()

    # Remove events on first day of month (artificial aggregation)
    first_day_mask = cleaned_data["date"].dt.day == 1
    events_removed_first_day = first_day_mask.sum()
    cleaned_data = cleaned_data[~first_day_mask]
    print(f"Removed {events_removed_first_day} events on first day of month")

    # Remove events with severity score = 0 (likely data artifacts)
    zero_severity_mask = cleaned_data["severity_score"] == 0
    events_removed_zero_severity = zero_severity_mask.sum()
    cleaned_data = cleaned_data[~zero_severity_mask]
    print(f"Removed {events_removed_zero_severity} events with zero severity")

    # Remove duplicate events on same date (keep highest severity)
    cleaned_data = cleaned_data.sort_values(
        ["date", "severity_score"], ascending=[True, False]
    )
    cleaned_data = cleaned_data.drop_duplicates(subset=["date"], keep="first")
    print(f"Removed duplicate events, keeping highest severity per date")

    # Remove events before 2005 (data quality issues in early years)
    early_years_mask = cleaned_data["date"].dt.year < 2005
    events_removed_early = early_years_mask.sum()
    cleaned_data = cleaned_data[~early_years_mask]
    print(f"Removed {events_removed_early} events before 2005 (data quality issues)")

    print(f"Final cleaned EU events: {len(cleaned_data)}")
    print(f"Data reduction: {len(eu_storm_events) - len(cleaned_data)} events removed")

    return cleaned_data


def analyze_cleaned_data(cleaned_data):
    """Analyze the cleaned data to verify quality improvements."""
    print("\n=== CLEANED DATA ANALYSIS ===")

    # Check date distribution
    print("Date range:", cleaned_data["date"].min(), "to", cleaned_data["date"].max())
    print("Years covered:", cleaned_data["date"].dt.year.nunique())

    # Check monthly distribution
    monthly_counts = cleaned_data.groupby(cleaned_data["date"].dt.month).size()
    print("\nMonthly distribution (cleaned):")
    month_names = [
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    ]
    for i, count in monthly_counts.items():
        print(f"   {month_names[i-1]}: {count} events")

    # Check severity distribution
    severity_stats = cleaned_data["severity_score"].describe()
    print(f"\nSeverity statistics:")
    print(f"   Mean: {severity_stats['mean']:.2f}")
    print(f"   Median: {severity_stats['50%']:.2f}")
    print(f"   Min: {severity_stats['min']:.2f}")
    print(f"   Max: {severity_stats['max']:.2f}")

    # Check for remaining patterns
    first_day_remaining = (cleaned_data["date"].dt.day == 1).sum()
    print(f"\nRemaining events on first day of month: {first_day_remaining}")

    return monthly_counts


def regenerate_timeline_figures(cleaned_data, us_storm_events):
    """Regenerate timeline figures with cleaned EU data."""
    print("\n=== REGENERATING TIMELINE FIGURES ===")

    # Prepare US data
    us_events = us_storm_events[us_storm_events["region"] == "US"]
    us_monthly = (
        us_events.groupby(us_events["date"].dt.to_period("M"))
        .size()
        .reset_index(name="count")
    )
    us_monthly["date"] = us_monthly["date"].dt.to_timestamp()

    # Prepare cleaned EU data
    eu_monthly = (
        cleaned_data.groupby(cleaned_data["date"].dt.to_period("M"))
        .size()
        .reset_index(name="count")
    )
    eu_monthly["date"] = eu_monthly["date"].dt.to_timestamp()

    # Create improved timeline figure
    fig, ax = plt.subplots(figsize=(16, 8))

    # Plot both regions
    ax.plot(
        us_monthly["date"],
        us_monthly["count"],
        label="USA",
        color="#1f77b4",
        linewidth=2,
        alpha=0.8,
    )
    ax.plot(
        eu_monthly["date"],
        eu_monthly["count"],
        label="EU (Cleaned)",
        color="#ff7f0e",
        linewidth=2,
        alpha=0.8,
    )

    ax.set_title(
        "Event Timeline Comparison - USA vs EU (Cleaned Data, 2005-2025)",
        fontsize=16,
        fontweight="bold",
    )
    ax.set_xlabel("Date", fontsize=12)
    ax.set_ylabel("Events per Month", fontsize=12)
    ax.legend(fontsize=12)
    ax.grid(True, alpha=0.3)

    # Add some styling
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Add note about data cleaning
    ax.text(
        0.02,
        0.98,
        "Note: EU data cleaned to remove artificial aggregation patterns",
        transform=ax.transAxes,
        fontsize=10,
        verticalalignment="top",
        bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.8),
    )

    plt.tight_layout()

    # Save to both directories
    import os

    for d in ["reports/figures", "paper/figures"]:
        os.makedirs(d, exist_ok=True)
        path = os.path.join(d, "event_timeline_regional_comparison_cleaned.png")
        fig.savefig(path, bbox_inches="tight", dpi=300, facecolor="white")

    plt.close(fig)
    print("✓ Generated cleaned timeline figure")


def create_data_quality_report(original_data, cleaned_data):
    """Create a data quality report for the research paper."""
    report = {
        "original_events": len(original_data),
        "cleaned_events": len(cleaned_data),
        "events_removed": len(original_data) - len(cleaned_data),
        "removal_percentage": (len(original_data) - len(cleaned_data))
        / len(original_data)
        * 100,
        "cleaning_criteria": [
            "Removed events on first day of month (artificial aggregation)",
            "Removed events with zero severity score",
            "Removed duplicate events (kept highest severity)",
            "Removed events before 2005 (data quality issues)",
        ],
        "date_range_original": f"{original_data['date'].min().strftime('%Y-%m-%d')} to {original_data['date'].max().strftime('%Y-%m-%d')}",
        "date_range_cleaned": f"{cleaned_data['date'].min().strftime('%Y-%m-%d')} to {cleaned_data['date'].max().strftime('%Y-%m-%d')}",
        "severity_stats_original": original_data["severity_score"].describe().to_dict(),
        "severity_stats_cleaned": cleaned_data["severity_score"].describe().to_dict(),
    }

    return report


def main():
    """Main function to clean EU data and regenerate figures."""
    print("EU Data Cleaning and Timeline Regeneration")
    print("=" * 50)

    # Load data
    print("Loading data...")
    eu_storm_events = pd.read_csv("data/raw/eu_storm_events.csv")
    eu_storm_events["date"] = pd.to_datetime(eu_storm_events["date"])

    us_storm_events = pd.read_csv("data/raw/all_storm_events.csv")
    us_storm_events["date"] = pd.to_datetime(us_storm_events["date"])

    # Clean EU data
    cleaned_eu_data = clean_eu_data(eu_storm_events)

    # Analyze cleaned data
    monthly_counts = analyze_cleaned_data(cleaned_eu_data)

    # Regenerate timeline figures
    regenerate_timeline_figures(cleaned_eu_data, us_storm_events)

    # Create data quality report
    quality_report = create_data_quality_report(eu_storm_events, cleaned_eu_data)

    # Save cleaned data
    cleaned_eu_data.to_csv("data/processed/eu_storm_events_cleaned.csv", index=False)
    print("✓ Saved cleaned EU data to data/processed/eu_storm_events_cleaned.csv")

    # Save quality report
    import json

    with open("data/processed/eu_data_quality_report.json", "w") as f:
        json.dump(quality_report, f, indent=2, default=str)
    print("✓ Saved data quality report to data/processed/eu_data_quality_report.json")

    print("\n" + "=" * 50)
    print("EU Data Cleaning Complete!")
    print(f"Original events: {quality_report['original_events']}")
    print(f"Cleaned events: {quality_report['cleaned_events']}")
    print(
        f"Events removed: {quality_report['events_removed']} ({quality_report['removal_percentage']:.1f}%)"
    )


if __name__ == "__main__":
    main()
