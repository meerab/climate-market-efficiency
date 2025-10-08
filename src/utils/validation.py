"""
Data validation utilities for the Climate→Market Risk Research System.

This module provides functions for validating data quality, checking
statistical properties, and ensuring data meets research requirements.
"""

from typing import Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import zscore
from statsmodels.tsa.stattools import adfuller

from .logging import get_logger


def validate_dataframe(
    df: pd.DataFrame,
    required_columns: Optional[List[str]] = None,
    min_rows: int = 1,
    max_missing_pct: float = 0.05,
    check_duplicates: bool = True,
    check_outliers: bool = True,
    outlier_threshold: float = 3.0,
) -> Dict[str, Union[bool, str, Dict]]:
    """
    Comprehensive DataFrame validation for research data quality.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame to validate.
    required_columns : list of str, optional
        Columns that must be present in the DataFrame.
    min_rows : int
        Minimum number of rows required.
    max_missing_pct : float
        Maximum percentage of missing values allowed (0-1).
    check_duplicates : bool
        Whether to check for duplicate rows.
    check_outliers : bool
        Whether to check for statistical outliers.
    outlier_threshold : float
        Z-score threshold for outlier detection.

    Returns
    -------
    dict
        Validation results with keys:
        - 'valid': bool - Whether validation passed
        - 'errors': list - List of error messages
        - 'warnings': list - List of warning messages
        - 'stats': dict - Summary statistics
    """
    logger = get_logger("validation")
    errors = []
    warnings = []
    stats = {}

    # Basic structure checks
    if df.empty:
        errors.append("DataFrame is empty")
        return {"valid": False, "errors": errors, "warnings": warnings, "stats": stats}

    if len(df) < min_rows:
        errors.append(f"DataFrame has {len(df)} rows, minimum required: {min_rows}")

    # Required columns check
    if required_columns:
        missing_cols = set(required_columns) - set(df.columns)
        if missing_cols:
            errors.append(f"Missing required columns: {missing_cols}")

    # Missing data check
    missing_pct = df.isnull().sum() / len(df)
    high_missing_cols = missing_pct[missing_pct > max_missing_pct]
    if len(high_missing_cols) > 0:
        errors.append(
            f"Columns with >{max_missing_pct*100}% missing data: {high_missing_cols.to_dict()}"
        )

    stats["missing_data"] = missing_pct.to_dict()

    # Duplicate check
    if check_duplicates:
        n_duplicates = df.duplicated().sum()
        if n_duplicates > 0:
            errors.append(f"Found {n_duplicates} duplicate rows")
        stats["duplicates"] = n_duplicates

    # Outlier check
    if check_outliers:
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        outlier_stats = {}

        for col in numeric_cols:
            if df[col].notna().sum() > 0:  # Only check if column has data
                z_scores = np.abs(zscore(df[col].dropna()))
                outliers = (z_scores > outlier_threshold).sum()
                outlier_pct = outliers / len(df[col].dropna()) * 100

                outlier_stats[col] = {"count": outliers, "percentage": outlier_pct}

                if outlier_pct > 10:  # More than 10% outliers
                    warnings.append(f"Column '{col}' has {outlier_pct:.1f}% outliers")

        stats["outliers"] = outlier_stats

    # Data type consistency
    dtype_issues = []
    for col in df.columns:
        if df[col].dtype == "object":
            # Check if object column could be numeric
            try:
                pd.to_numeric(df[col].dropna())
                dtype_issues.append(
                    f"Column '{col}' appears numeric but has object dtype"
                )
            except (ValueError, TypeError):
                pass

    if dtype_issues:
        warnings.extend(dtype_issues)

    # Summary statistics
    stats["shape"] = df.shape
    stats["memory_usage_mb"] = df.memory_usage(deep=True).sum() / 1024**2
    stats["dtypes"] = df.dtypes.to_dict()

    valid = len(errors) == 0

    if valid:
        logger.info(f"DataFrame validation passed: {df.shape}")
    else:
        logger.error(f"DataFrame validation failed: {errors}")

    return {"valid": valid, "errors": errors, "warnings": warnings, "stats": stats}


def check_stationarity(
    series: pd.Series,
    test_type: str = "adf",
    significance_level: float = 0.05,
    max_lags: Optional[int] = None,
) -> Dict[str, Union[bool, float, str]]:
    """
    Test time series stationarity using Augmented Dickey-Fuller test.

    Parameters
    ----------
    series : pd.Series
        Time series to test.
    test_type : str
        Type of stationarity test ('adf', 'kpss', 'pp').
    significance_level : float
        Significance level for the test.
    max_lags : int, optional
        Maximum number of lags for ADF test. If None, auto-selected.

    Returns
    -------
    dict
        Test results with keys:
        - 'stationary': bool - Whether series is stationary
        - 'p_value': float - P-value of the test
        - 'test_statistic': float - Test statistic
        - 'critical_values': dict - Critical values at different levels
        - 'method': str - Test method used
    """
    logger = get_logger("stationarity")

    # Remove missing values
    clean_series = series.dropna()

    if len(clean_series) < 10:
        logger.warning("Series too short for stationarity test")
        return {
            "stationary": False,
            "p_value": 1.0,
            "test_statistic": np.nan,
            "critical_values": {},
            "method": test_type,
            "error": "Series too short",
        }

    if test_type.lower() == "adf":
        try:
            result = adfuller(clean_series, maxlag=max_lags)

            return {
                "stationary": result[1] < significance_level,
                "p_value": result[1],
                "test_statistic": result[0],
                "critical_values": {
                    "1%": result[4]["1%"],
                    "5%": result[4]["5%"],
                    "10%": result[4]["10%"],
                },
                "method": "ADF",
            }
        except ValueError as e:
            if "constant" in str(e).lower():
                logger.warning("Series is constant, cannot perform ADF test")
                return {
                    "stationary": False,
                    "p_value": 1.0,
                    "test_statistic": np.nan,
                    "critical_values": {},
                    "method": "ADF",
                    "error": "Series is constant",
                }
            else:
                raise

    raise ValueError(f"Unsupported test type: {test_type}")


def validate_time_series(
    df: pd.DataFrame,
    date_column: str,
    frequency: str = "D",
    check_gaps: bool = True,
    check_frequency: bool = True,
) -> Dict[str, Union[bool, str, Dict]]:
    """
    Validate time series specific properties.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame with time series data.
    date_column : str
        Name of the date/time column.
    frequency : str
        Expected frequency ('D' for daily, 'H' for hourly, etc.).
    check_gaps : bool
        Whether to check for missing dates.
    check_frequency : bool
        Whether to validate frequency consistency.

    Returns
    -------
    dict
        Validation results for time series properties.
    """
    logger = get_logger("time_series_validation")
    errors = []
    warnings = []
    stats = {}

    if date_column not in df.columns:
        errors.append(f"Date column '{date_column}' not found")
        return {"valid": False, "errors": errors, "warnings": warnings, "stats": stats}

    # Convert to datetime if needed
    try:
        df[date_column] = pd.to_datetime(df[date_column])
    except Exception as e:
        errors.append(f"Could not convert '{date_column}' to datetime: {str(e)}")
        return {"valid": False, "errors": errors, "warnings": warnings, "stats": stats}

    # Sort by date
    df_sorted = df.sort_values(date_column)

    # Check for gaps
    if check_gaps:
        expected_dates = pd.date_range(
            start=df_sorted[date_column].min(),
            end=df_sorted[date_column].max(),
            freq=frequency,
        )

        actual_dates = set(df_sorted[date_column])
        missing_dates = set(expected_dates) - actual_dates

        if missing_dates:
            gap_pct = len(missing_dates) / len(expected_dates) * 100
            warnings.append(
                f"Found {len(missing_dates)} missing dates ({gap_pct:.1f}% of expected)"
            )
            stats["missing_dates"] = sorted(list(missing_dates))
            stats["gap_percentage"] = gap_pct

    # Check frequency consistency
    if check_frequency and len(df_sorted) > 1:
        date_diffs = df_sorted[date_column].diff().dropna()
        mode_diff = date_diffs.mode().iloc[0] if len(date_diffs) > 0 else None

        if mode_diff:
            expected_diff = pd.Timedelta(frequency)
            if abs(mode_diff - expected_diff) > pd.Timedelta("1 hour"):
                warnings.append(
                    f"Frequency appears to be {mode_diff}, expected {expected_diff}"
                )

        stats["date_differences"] = {
            "mean": str(date_diffs.mean()),
            "median": str(date_diffs.median()),
            "mode": str(mode_diff),
            "std": str(date_diffs.std()),
        }

    # Time range stats
    stats["time_range"] = {
        "start": str(df_sorted[date_column].min()),
        "end": str(df_sorted[date_column].max()),
        "duration_days": (
            df_sorted[date_column].max() - df_sorted[date_column].min()
        ).days,
        "total_observations": len(df_sorted),
    }

    valid = len(errors) == 0

    if valid:
        logger.info(f"Time series validation passed: {len(df_sorted)} observations")
    else:
        logger.error(f"Time series validation failed: {errors}")

    return {"valid": valid, "errors": errors, "warnings": warnings, "stats": stats}


def validate_correlation_matrix(
    corr_matrix: pd.DataFrame,
    min_correlation: float = 0.1,
    max_correlation: float = 0.95,
    check_multicollinearity: bool = True,
) -> Dict[str, Union[bool, List, Dict]]:
    """
    Validate correlation matrix for potential issues.

    Parameters
    ----------
    corr_matrix : pd.DataFrame
        Correlation matrix to validate.
    min_correlation : float
        Minimum expected correlation threshold.
    max_correlation : float
        Maximum correlation threshold (multicollinearity warning).
    check_multicollinearity : bool
        Whether to check for multicollinearity issues.

    Returns
    -------
    dict
        Validation results for correlation matrix.
    """
    logger = get_logger("correlation_validation")
    warnings = []
    stats = {}

    # Check for perfect correlations
    perfect_corr = []
    for i, col_i in enumerate(corr_matrix.columns):
        for j, col_j in enumerate(corr_matrix.columns[i + 1 :], start=i + 1):
            corr_val = corr_matrix.iloc[i, j]
            if abs(corr_val) > max_correlation:
                perfect_corr.append((col_i, col_j, corr_val))

    if perfect_corr:
        warnings.append(
            f"Found {len(perfect_corr)} highly correlated pairs: {perfect_corr}"
        )

    # Check for very low correlations
    low_corr = []
    for i, col_i in enumerate(corr_matrix.columns):
        for j, col_j in enumerate(corr_matrix.columns[i + 1 :], start=i + 1):
            corr_val = abs(corr_matrix.iloc[i, j])
            if corr_val < min_correlation:
                low_corr.append((col_i, col_j, corr_val))

    if low_corr:
        warnings.append(f"Found {len(low_corr)} low correlation pairs: {low_corr}")

    # Multicollinearity check
    if check_multicollinearity and len(corr_matrix) > 1:
        try:
            # Calculate condition number
            eigenvals = np.linalg.eigvals(corr_matrix.values)
            # Filter out zero eigenvalues
            eigenvals = eigenvals[eigenvals > 1e-10]
            if len(eigenvals) > 0:
                condition_number = np.sqrt(eigenvals.max() / eigenvals.min())

                if condition_number > 30:
                    warnings.append(
                        f"High multicollinearity detected (condition number: {condition_number:.2f})"
                    )

                stats["condition_number"] = condition_number
        except (np.linalg.LinAlgError, ValueError):
            warnings.append(
                "Could not calculate condition number for multicollinearity check"
            )

    # Summary statistics
    if len(corr_matrix) > 1:
        corr_values = corr_matrix.values[np.triu_indices_from(corr_matrix.values, k=1)]
        if len(corr_values) > 0:
            stats["correlation_stats"] = {
                "mean": float(np.mean(corr_values)),
                "std": float(np.std(corr_values)),
                "min": float(np.min(corr_values)),
                "max": float(np.max(corr_values)),
                "median": float(np.median(corr_values)),
            }
        else:
            stats["correlation_stats"] = {
                "mean": 0.0,
                "std": 0.0,
                "min": 0.0,
                "max": 0.0,
                "median": 0.0,
            }
    else:
        stats["correlation_stats"] = {
            "mean": 0.0,
            "std": 0.0,
            "min": 0.0,
            "max": 0.0,
            "median": 0.0,
        }

    valid = len(warnings) == 0

    if valid:
        logger.info("Correlation matrix validation passed")
    else:
        logger.warning(f"Correlation matrix validation warnings: {warnings}")

    return {"valid": valid, "warnings": warnings, "stats": stats}
