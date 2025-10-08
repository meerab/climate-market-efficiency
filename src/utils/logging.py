"""
Logging utilities for the Climate→Market Risk Research System.

This module provides centralized logging configuration and utilities
for consistent logging across all components of the research pipeline.
"""

import logging
import sys
from pathlib import Path
from typing import Optional

from .config import get_settings


def setup_logging(
    level: Optional[str] = None,
    log_file: Optional[str] = None,
    format_string: Optional[str] = None,
) -> None:
    """
    Set up logging configuration for the application.

    Parameters
    ----------
    level : str, optional
        Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
        If None, uses value from configuration.
    log_file : str, optional
        Path to log file. If None, uses value from configuration.
    format_string : str, optional
        Log message format string. If None, uses value from configuration.
    """
    settings = get_settings()

    # Use provided values or fall back to configuration
    log_level = level or settings.logging.level
    log_file_path = log_file or settings.logging.file
    log_format = format_string or settings.logging.format

    # Create logs directory if it doesn't exist
    log_path = Path(log_file_path)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    # Configure logging
    try:
        level = getattr(logging, log_level.upper())
    except AttributeError:
        # Invalid log level, default to INFO
        level = logging.INFO

    # Clear existing handlers to avoid duplicates
    root_logger = logging.getLogger()
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    # Create handlers
    handlers = []

    # File handler
    if log_file_path:
        file_handler = logging.FileHandler(log_file_path)
        file_handler.setFormatter(logging.Formatter(log_format))
        handlers.append(file_handler)

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(logging.Formatter(log_format))
    handlers.append(console_handler)

    # Configure root logger
    logging.basicConfig(
        level=level,
        handlers=handlers,
        force=True,  # Override any existing configuration
    )

    # Set specific logger levels for external libraries
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("requests").setLevel(logging.WARNING)
    logging.getLogger("matplotlib").setLevel(logging.WARNING)
    logging.getLogger("PIL").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance for the specified module.

    Parameters
    ----------
    name : str
        Name of the logger (typically __name__ of the calling module).

    Returns
    -------
    logging.Logger
        Configured logger instance.
    """
    return logging.getLogger(name)


class LoggerMixin:
    """
    Mixin class that provides logging functionality to any class.

    Usage:
        class MyClass(LoggerMixin):
            def __init__(self):
                self.logger = self.get_logger(__name__)
    """

    @property
    def logger(self) -> logging.Logger:
        """Get logger for this class."""
        return get_logger(self.__class__.__name__)

    def get_logger(self, name: str) -> logging.Logger:
        """Get logger with specified name."""
        return get_logger(name)


def log_function_call(func):
    """
    Decorator to log function calls with parameters and execution time.

    Parameters
    ----------
    func : callable
        Function to decorate.

    Returns
    -------
    callable
        Decorated function with logging.
    """
    import functools
    import time

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger = get_logger(func.__module__)

        # Log function entry
        logger.info(f"Calling {func.__name__} with args={args}, kwargs={kwargs}")

        start_time = time.time()

        try:
            result = func(*args, **kwargs)
            execution_time = time.time() - start_time
            logger.info(
                f"{func.__name__} completed successfully in {execution_time:.2f}s"
            )
            return result

        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(
                f"{func.__name__} failed after {execution_time:.2f}s: {str(e)}"
            )
            raise

    return wrapper


def log_data_quality(df, name: str = "DataFrame") -> None:
    """
    Log data quality metrics for a DataFrame.

    Parameters
    ----------
    df : pandas.DataFrame
        DataFrame to analyze.
    name : str
        Name to use in log messages.
    """
    logger = get_logger("data_quality")

    if df is None:
        logger.warning(f"{name} is None, cannot analyze data quality")
        return

    logger.info(f"{name} shape: {df.shape}")
    logger.info(
        f"{name} memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB"
    )

    # Missing data
    missing_pct = (df.isnull().sum() / len(df) * 100).round(2)
    if missing_pct.any():
        logger.warning(f"{name} missing data:\n{missing_pct[missing_pct > 0]}")
    else:
        logger.info(f"{name} has no missing data")

    # Data types
    logger.info(f"{name} data types:\n{df.dtypes}")

    # Numeric columns summary
    numeric_cols = df.select_dtypes(include=["number"]).columns
    if len(numeric_cols) > 0:
        logger.info(f"{name} numeric summary:\n{df[numeric_cols].describe()}")


def log_api_call(url: str, status_code: int, response_time: float) -> None:
    """
    Log API call details.

    Parameters
    ----------
    url : str
        API endpoint URL.
    status_code : int
        HTTP status code.
    response_time : float
        Response time in seconds.
    """
    logger = get_logger("api_calls")

    if status_code == 200:
        logger.info(
            f"API call successful: {url} ({status_code}) in {response_time:.2f}s"
        )
    elif status_code == 429:
        logger.warning(f"Rate limited: {url} ({status_code}) in {response_time:.2f}s")
    else:
        logger.error(f"API call failed: {url} ({status_code}) in {response_time:.2f}s")
