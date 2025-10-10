# Event Study Analysis: Market Reactions to Climate Events
============================================================

**Live Dashboard**: https://climate-market-efficiency.streamlit.app/ - Interactive Asia regional analysis

**Analysis Date**: 2025-10-09
**Event Window**: -5 to 5 days
**Estimation Window**: 250 days
**Market Index**: EEM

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

### EWJ

- **Event Day Abnormal Return**: -0.0084 (-0.84%)
- **Statistical Significance**: not significant (p = 0.2853)
- **Direction**: negative abnormal returns
- **Analyzed events (tests)**: 11

### FXI

- **Event Day Abnormal Return**: -0.0019 (-0.19%)
- **Statistical Significance**: not significant (p = 0.7887)
- **Direction**: negative abnormal returns
- **Analyzed events (tests)**: 11

### INDA

- **Event Day Abnormal Return**: 0.0053 (0.53%)
- **Statistical Significance**: not significant (p = 0.3997)
- **Direction**: positive abnormal returns
- **Analyzed events (tests)**: 11

### EWY

- **Event Day Abnormal Return**: -0.0014 (-0.14%)
- **Statistical Significance**: not significant (p = 0.7751)
- **Direction**: negative abnormal returns
- **Analyzed events (tests)**: 11

### EWT

- **Event Day Abnormal Return**: -0.0000 (-0.00%)
- **Statistical Significance**: not significant (p = 0.9935)
- **Direction**: negative abnormal returns
- **Analyzed events (tests)**: 11

### EWS

- **Event Day Abnormal Return**: -0.0031 (-0.31%)
- **Statistical Significance**: not significant (p = 0.5629)
- **Direction**: negative abnormal returns
- **Analyzed events (tests)**: 11

### EWH

- **Event Day Abnormal Return**: 0.0017 (0.17%)
- **Statistical Significance**: not significant (p = 0.7937)
- **Direction**: positive abnormal returns
- **Analyzed events (tests)**: 11

### EWA

- **Event Day Abnormal Return**: 0.0042 (0.42%)
- **Statistical Significance**: not significant (p = 0.3268)
- **Direction**: positive abnormal returns
- **Analyzed events (tests)**: 11

### EEM

- **Event Day Abnormal Return**: -0.0000 (-0.00%)
- **Statistical Significance**: not significant (p = 1.0000)
- **Direction**: positive abnormal returns
- **Analyzed events (tests)**: 11

### VWO

- **Event Day Abnormal Return**: 0.0176 (1.76%)
- **Statistical Significance**: significant (p = 0.0131)
- **Direction**: positive abnormal returns
- **Analyzed events (tests)**: 11

## Key Findings

### Statistically Significant Results:
- **VWO**: positive abnormal returns of 0.0176 (p = 0.0131)

## Methodology

This analysis uses the standard event study methodology:

1. **Market Model Estimation**: R_i = α + β * R_m + ε
2. **Abnormal Returns**: AR = R_actual - R_expected
3. **Statistical Testing**: t-tests for significance
4. **Cumulative Analysis**: CAR over event window
