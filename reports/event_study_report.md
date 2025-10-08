# Event Study Analysis: Market Reactions to Climate Events
============================================================

**Analysis Date**: 2025-10-08
**Event Window**: -5 to 5 days
**Estimation Window**: 250 days
**Market Index**: SPY

## Executive Summary

This event study analyzes market reactions to 19148 significant climate events.

### XLE (Energy Sector)

- **Event Day Abnormal Return**: -0.0006 (-0.06%)
- **Statistical Significance**: significant (p = 0.0000)
- **Direction**: negative abnormal returns
- **Valid Events**: 18992

### SPY

- **Event Day Abnormal Return**: -0.0000 (-0.00%)
- **Statistical Significance**: not significant (p = nan)
- **Direction**: positive abnormal returns
- **Valid Events**: 18992

### QQQ

- **Event Day Abnormal Return**: 0.0001 (0.01%)
- **Statistical Significance**: not significant (p = 0.1335)
- **Direction**: positive abnormal returns
- **Valid Events**: 18992

## Key Findings

### Statistically Significant Results:
- **XLE**: negative abnormal returns of -0.0006 (p = 0.0000)

## Methodology

This analysis uses the standard event study methodology:

1. **Market Model Estimation**: R_i = α + β * R_m + ε
2. **Abnormal Returns**: AR = R_actual - R_expected
3. **Statistical Testing**: t-tests for significance
4. **Cumulative Analysis**: CAR over event window
