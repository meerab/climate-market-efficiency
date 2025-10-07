# Event Study Analysis: Market Reactions to Climate Events
============================================================

**Analysis Date**: 2025-10-07
**Event Window**: -5 to 5 days
**Estimation Window**: 250 days
**Market Index**: SPY

## Executive Summary

This event study analyzes market reactions to 19148 significant climate events.

### XLE (Energy Sector)

- **Event Day Abnormal Return**: -0.0002 (-0.02%)
- **Statistical Significance**: not significant (p = 0.0521)
- **Direction**: negative abnormal returns
- **Valid Events**: 14617

### SPY

- **Event Day Abnormal Return**: -0.0000 (-0.00%)
- **Statistical Significance**: not significant (p = nan)
- **Direction**: positive abnormal returns
- **Valid Events**: 14617

### QQQ

- **Event Day Abnormal Return**: -0.0001 (-0.01%)
- **Statistical Significance**: significant (p = 0.0132)
- **Direction**: negative abnormal returns
- **Valid Events**: 14617

### EZU

- **Event Day Abnormal Return**: 0.0003 (0.03%)
- **Statistical Significance**: significant (p = 0.0001)
- **Direction**: positive abnormal returns
- **Valid Events**: 14617

### VGK

- **Event Day Abnormal Return**: 0.0002 (0.02%)
- **Statistical Significance**: significant (p = 0.0275)
- **Direction**: positive abnormal returns
- **Valid Events**: 14617

## Key Findings

### Statistically Significant Results:
- **QQQ**: negative abnormal returns of -0.0001 (p = 0.0132)
- **EZU**: positive abnormal returns of 0.0003 (p = 0.0001)
- **VGK**: positive abnormal returns of 0.0002 (p = 0.0275)

## Methodology

This analysis uses the standard event study methodology:

1. **Market Model Estimation**: R_i = α + β * R_m + ε
2. **Abnormal Returns**: AR = R_actual - R_expected
3. **Statistical Testing**: t-tests for significance
4. **Cumulative Analysis**: CAR over event window
