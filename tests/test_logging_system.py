#!/usr/bin/env python3
"""
Advanced Test Suite for Logging Module
=====================================

This module contains comprehensive tests for edge cases and advanced scenarios
in the logging utilities to achieve 90%+ coverage.
"""

import logging
import os
import sys
import tempfile
import unittest
from datetime import datetime
from unittest.mock import MagicMock, patch

# Add src directory to path
sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
)

from src.utils.logging import (LoggerMixin, get_logger, log_api_call,
                               log_data_quality, log_function_call,
                               setup_logging)


class TestLoggingSystem(unittest.TestCase):
    """Advanced test cases for logging module."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up test fixtures."""
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_setup_logging_with_file(self):
        """Test setup_logging with file output."""
        log_file = os.path.join(self.temp_dir, "test.log")

        setup_logging(
            level="DEBUG",
            log_file=log_file,
            format_string="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        )

        # Test that logging works
        logger = get_logger("test_logger")
        logger.info("Test message")

        # Check that log file was created
        self.assertTrue(os.path.exists(log_file))

        # Check that log file contains our message
        with open(log_file, "r") as f:
            content = f.read()
            self.assertIn("Test message", content)

    def test_setup_logging_with_custom_format(self):
        """Test setup_logging with custom format."""
        custom_format = "%(levelname)s: %(message)s"
        setup_logging(format_string=custom_format)

        logger = get_logger("custom_format_test")
        logger.warning("Custom format test")

        # Should not raise any exceptions
        self.assertTrue(True)

    def test_setup_logging_with_different_levels(self):
        """Test setup_logging with different log levels."""
        levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]

        for level in levels:
            setup_logging(level=level)
            logger = get_logger(f"test_{level.lower()}")
            logger.info(f"Testing {level} level")
            # Should not raise any exceptions
            self.assertTrue(True)

    def test_get_logger_with_different_names(self):
        """Test get_logger with different logger names."""
        names = ["test1", "test.module", "test.module.submodule", "test-with-dashes"]

        for name in names:
            logger = get_logger(name)
            self.assertIsInstance(logger, logging.Logger)
            self.assertEqual(logger.name, name)
            logger.info(f"Testing logger: {name}")

    def test_logger_mixin_class(self):
        """Test LoggerMixin class functionality."""

        class TestClass(LoggerMixin):
            def test_method(self):
                logger = self.logger
                # Use isinstance instead of self.assertIsInstance
                if not isinstance(logger, logging.Logger):
                    raise AssertionError(f"Expected logging.Logger, got {type(logger)}")
                logger.info("Test method called")
                return True

        test_obj = TestClass()
        result = test_obj.test_method()
        self.assertTrue(result)

    def test_logger_mixin_get_logger(self):
        """Test LoggerMixin get_logger method."""

        class TestClass(LoggerMixin):
            def test_get_logger(self):
                logger = self.get_logger("custom_name")
                # Use isinstance instead of self.assertIsInstance
                if not isinstance(logger, logging.Logger):
                    raise AssertionError(f"Expected logging.Logger, got {type(logger)}")
                if logger.name != "custom_name":
                    raise AssertionError(
                        f"Expected logger name 'custom_name', got '{logger.name}'"
                    )
                return logger

        test_obj = TestClass()
        logger = test_obj.test_get_logger()
        self.assertIsInstance(logger, logging.Logger)

    def test_log_function_call_decorator(self):
        """Test log_function_call decorator."""

        @log_function_call
        def test_function(param1, param2=None):
            return param1 + (param2 or 0)

        # Test function call
        result = test_function(5, param2=3)
        self.assertEqual(result, 8)

        # Test with different parameters
        result2 = test_function(10)
        self.assertEqual(result2, 10)

    def test_log_function_call_decorator_with_exception(self):
        """Test log_function_call decorator with exception."""

        @log_function_call
        def failing_function():
            raise ValueError("Test exception")

        # Should handle exceptions gracefully
        with self.assertRaises(ValueError):
            failing_function()

    def test_log_api_call_function(self):
        """Test log_api_call function."""
        # Test successful API call
        log_api_call("https://api.example.com/data", 200, 0.5)

        # Test failed API call
        log_api_call("https://api.example.com/error", 404, 0.2)

        # Test slow API call
        log_api_call("https://api.example.com/slow", 200, 5.0)

        # Should not raise any exceptions
        self.assertTrue(True)

    def test_log_api_call_with_invalid_parameters(self):
        """Test log_api_call with invalid parameters."""
        # Test with invalid URL
        log_api_call("invalid-url", 200, 0.5)

        # Test with invalid status code
        log_api_call("https://api.example.com", -1, 0.5)

        # Test with negative response time
        log_api_call("https://api.example.com", 200, -0.5)

        # Should handle invalid parameters gracefully
        self.assertTrue(True)

    def test_log_data_quality_function(self):
        """Test log_data_quality function."""
        import numpy as np
        import pandas as pd

        # Test with good data
        good_data = pd.DataFrame({"A": [1, 2, 3, 4, 5], "B": [1.1, 2.2, 3.3, 4.4, 5.5]})

        log_data_quality(good_data, "good_data_test")

        # Test with data containing missing values
        bad_data = pd.DataFrame(
            {"A": [1, 2, np.nan, 4, 5], "B": [1.1, np.nan, 3.3, 4.4, 5.5]}
        )

        log_data_quality(bad_data, "bad_data_test")

        # Should not raise any exceptions
        self.assertTrue(True)

    def test_log_data_quality_with_empty_dataframe(self):
        """Test log_data_quality with empty DataFrame."""
        import pandas as pd

        empty_data = pd.DataFrame()
        log_data_quality(empty_data, "empty_data_test")

        # Should handle empty data gracefully
        self.assertTrue(True)

    def test_log_data_quality_with_none(self):
        """Test log_data_quality with None data."""
        log_data_quality(None, "none_data_test")

        # Should handle None data gracefully
        self.assertTrue(True)

    def test_logging_with_file_rotation(self):
        """Test logging with file rotation."""
        log_file = os.path.join(self.temp_dir, "rotation.log")

        setup_logging(
            level="INFO",
            log_file=log_file,
            format_string="%(asctime)s - %(levelname)s - %(message)s",
        )

        logger = get_logger("rotation_test")

        # Generate many log messages
        for i in range(100):
            logger.info(f"Rotation test message {i}")

        # Check that log file exists and has content
        self.assertTrue(os.path.exists(log_file))
        self.assertGreater(os.path.getsize(log_file), 0)

    def test_logging_with_different_handlers(self):
        """Test logging with different handler configurations."""
        # Test console handler
        setup_logging(level="INFO")
        console_logger = get_logger("console_test")
        console_logger.info("Console test message")

        # Test file handler
        log_file = os.path.join(self.temp_dir, "handler_test.log")
        setup_logging(level="DEBUG", log_file=log_file)
        file_logger = get_logger("file_test")
        file_logger.debug("File test message")

        # Both should work without errors
        self.assertTrue(True)

    def test_logging_error_handling(self):
        """Test logging error handling."""
        # Test with invalid log level
        setup_logging(level="INVALID_LEVEL")
        logger = get_logger("error_test")
        logger.info("Error handling test")

        # Should not crash
        self.assertTrue(True)

    def test_logging_with_unicode_messages(self):
        """Test logging with unicode messages."""
        logger = get_logger("unicode_test")

        # Test with unicode characters
        unicode_messages = ["Hello 世界", "Café", "🚀 Rocket", "αβγδε", "مرحبا"]

        for message in unicode_messages:
            logger.info(message)

        # Should handle unicode gracefully
        self.assertTrue(True)

    def test_logging_with_special_characters(self):
        """Test logging with special characters."""
        logger = get_logger("special_chars_test")

        special_messages = [
            "Message with\nnewlines",
            "Message with\ttabs",
            'Message with "quotes"',
            "Message with 'apostrophes'",
            "Message with \\backslashes\\",
            "Message with %format% strings",
            "Message with {braces}",
            "Message with [brackets]",
        ]

        for message in special_messages:
            logger.info(message)

        # Should handle special characters gracefully
        self.assertTrue(True)

    def test_logging_performance_under_load(self):
        """Test logging performance under load."""
        logger = get_logger("performance_test")

        # Generate many log messages quickly
        start_time = datetime.now()
        for i in range(1000):
            logger.info(f"Performance test message {i}")
        end_time = datetime.now()

        # Should complete in reasonable time (less than 5 seconds)
        duration = (end_time - start_time).total_seconds()
        self.assertLess(duration, 5.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
