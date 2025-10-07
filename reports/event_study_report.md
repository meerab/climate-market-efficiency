# Event Study Analysis: Market Reactions to Climate Events
============================================================

**Analysis Date**: 2025-10-07
**Event Window**: -5 to 5 days
**Estimation Window**: 250 days
**Market Index**: SPY

## Executive Summary

This event study analyzes market reactions to 65 significant climate events.

### XLE (Energy Sector)

- **Event Day Abnormal Return**: -0.0038 (-0.38%)
- **Statistical Significance**: not significant (p = 0.1349)
- **Direction**: negative abnormal returns
- **Valid Events**: 63

### SPY

- **Event Day Abnormal Return**: 0.0000 (0.00%)
- **Statistical Significance**: not significant (p = nan)
- **Direction**: positive abnormal returns
- **Valid Events**: 63

### QQQ

- **Event Day Abnormal Return**: 0.0004 (0.04%)
- **Statistical Significance**: not significant (p = 0.7064)
- **Direction**: positive abnormal returns
- **Valid Events**: 63

## Key Findings

### No statistically significant results found at 5% level.

## Methodology

This analysis uses the standard event study methodology:

1. **Market Model Estimation**: R_i = α + β * R_m + ε
2. **Abnormal Returns**: AR = R_actual - R_expected
3. **Statistical Testing**: t-tests for significance
4. **Cumulative Analysis**: CAR over event window
