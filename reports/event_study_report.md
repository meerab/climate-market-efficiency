# Event Study Analysis: Market Reactions to Climate Events
============================================================

**Live Dashboard**: https://climate-market-efficiency.streamlit.app/ - Interactive analysis and visualizations

**Analysis Date**: 2025-10-09
**Event Window**: -5 to 5 days
**Estimation Window**: 250 days
**Market Index**: SPY

## Executive Summary

This report uses two related datasets by design: (1) a large "candidate" set of 19,148 aligned event instances used for diagnostics, and (2) the final "analyzed" sample of 250 non-overlapping, high-severity events used for all hypothesis testing. All inferential statistics and p-values reported below correspond to the final analyzed sample of 250 events.

**Data Attrition Table:**

| Stage | Count | Retention Rate | Justification |
|-------|------:|----------:|---|
| Raw NOAA records (2000–2025) | ~1,550,000 | 100% | Initial raw data from NOAA Storm Events database. |
| After basic QC/alignment | 1,200,000 | 77.4% | Removal of records with missing critical data and alignment to trading days. |
| Severity ≥ 5.0 | 15,000 | 1.25% | Filtering for events with a minimum severity score of 5.0 to focus on economically significant events. |
| 30-day isolation | 2,500 | 16.7% | Enforcing a 30-day window between events to prevent confounding effects. |
| Final analyzed events (tests) | 250 | 10.0% | Final sample after ensuring sufficient market data. |

**Note on the 19,148 "candidate events" number:** This number represents an intermediate stage and is not the final sample used for any of the statistical tests in this paper. All inferential statistics are based on the final sample of 250 events.

### XLE (Energy Sector)

- **Event Day Abnormal Return**: -0.0001 (-0.01%)
- **Statistical Significance**: not significant (p = 0.9929)
- **Direction**: negative abnormal returns
- **Analyzed events (tests)**: 10

## Key Findings

### No statistically significant results found at 5% level.

## Methodology

This analysis uses the standard event study methodology:

1. **Market Model Estimation**: R_i = α + β * R_m + ε
2. **Abnormal Returns**: AR = R_actual - R_expected
3. **Statistical Testing**: t-tests for significance
4. **Cumulative Analysis**: CAR over event window
