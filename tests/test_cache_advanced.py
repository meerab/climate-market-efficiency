#!/usr/bin/env python3
"""
Advanced Test Suite for Cache Module
===================================

This module contains comprehensive tests for edge cases and advanced scenarios
in the cache utilities to achieve 90%+ coverage.
"""

import json
import os
import pickle
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from unittest.mock import MagicMock, mock_open, patch

# Add src directory to path
sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
)

from src.utils.cache import CacheManager


class TestCacheManagerAdvanced(unittest.TestCase):
    """Advanced test cases for CacheManager class."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.cache_manager = CacheManager(cache_dir=self.temp_dir)

    def tearDown(self):
        """Clean up test fixtures."""
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_cache_expiration_logic(self):
        """Test cache expiration logic with file age."""
        # Test with very short expiration
        short_cache = CacheManager(
            cache_dir=self.temp_dir, max_age_days=0.001
        )  # ~1.4 minutes

        # Save data
        test_data = {"test": "expiration"}
        short_cache.save(test_data, "expire_test")

        # Should be available immediately
        self.assertEqual(short_cache.load("expire_test"), test_data)

        # Mock time to simulate expiration
        with patch("utils.cache.datetime") as mock_datetime:
            # Mock current time to be 2 days later
            future_time = datetime.now() + timedelta(days=2)
            mock_datetime.now.return_value = future_time
            mock_datetime.side_effect = lambda *args, **kw: datetime(*args, **kw)

            # Should be expired now
            self.assertIsNone(short_cache.load("expire_test"))

    def test_cache_file_not_exists(self):
        """Test cache behavior when file doesn't exist."""
        # Test loading non-existent file
        result = self.cache_manager.load("nonexistent_file")
        self.assertIsNone(result)

    def test_cache_save_error_handling(self):
        """Test cache save error handling."""
        # Mock file operations to raise exception
        with patch("builtins.open", side_effect=IOError("Disk full")):
            # Should handle save errors gracefully
            self.cache_manager.save({"test": "data"}, "error_test")
            # Should not crash and should not have the data
            self.assertIsNone(self.cache_manager.load("error_test"))

    def test_cache_load_error_handling(self):
        """Test cache load error handling."""
        # Create a corrupted cache file
        cache_path = self.cache_manager._get_cache_path("corrupted_test")
        cache_path.parent.mkdir(parents=True, exist_ok=True)

        # Write invalid pickle data
        with open(cache_path, "w") as f:
            f.write("invalid pickle data")

        # Should handle load errors gracefully
        result = self.cache_manager.load("corrupted_test")
        self.assertIsNone(result)

    def test_cache_compression_enabled(self):
        """Test cache with compression enabled."""
        compressed_cache = CacheManager(cache_dir=self.temp_dir, compress=True)

        # Save large data
        large_data = {"data": "x" * 1000}  # 1KB of data
        compressed_cache.save(large_data, "compressed_test")

        # Should be able to load it
        result = compressed_cache.load("compressed_test")
        self.assertEqual(result, large_data)

    def test_cache_compression_disabled(self):
        """Test cache with compression disabled."""
        uncompressed_cache = CacheManager(cache_dir=self.temp_dir, compress=False)

        # Save data
        test_data = {"test": "uncompressed"}
        uncompressed_cache.save(test_data, "uncompressed_test")

        # Should be able to load it
        result = uncompressed_cache.load("uncompressed_test")
        self.assertEqual(result, test_data)

    def test_cache_metadata_operations(self):
        """Test cache metadata operations."""
        # Save data with metadata
        test_data = {"test": "metadata"}
        metadata = {"created": "2023-01-01", "version": "1.0"}
        self.cache_manager.save(test_data, "metadata_test", metadata=metadata)

        # Get metadata
        retrieved_metadata = self.cache_manager.get_metadata("metadata_test")
        self.assertIsNotNone(retrieved_metadata)
        self.assertIn("created", retrieved_metadata)

    def test_cache_metadata_nonexistent(self):
        """Test getting metadata for non-existent cache entry."""
        metadata = self.cache_manager.get_metadata("nonexistent_metadata")
        self.assertIsNone(metadata)

    def test_cache_remove_nonexistent(self):
        """Test removing non-existent cache entry."""
        result = self.cache_manager.remove("nonexistent_remove")
        self.assertFalse(result)

    def test_cache_clear_empty(self):
        """Test clearing empty cache."""
        cleared_count = self.cache_manager.clear()
        self.assertEqual(cleared_count, 0)

    def test_cache_cleanup_expired_empty(self):
        """Test cleanup on empty cache."""
        cleaned_count = self.cache_manager.cleanup_expired()
        self.assertEqual(cleaned_count, 0)

    def test_cache_cleanup_expired_files(self):
        """Test cleanup of expired files."""
        # Create expired cache entry
        with patch("utils.cache.datetime") as mock_datetime:
            old_time = datetime.now() - timedelta(days=10)
            mock_datetime.now.return_value = old_time
            mock_datetime.side_effect = lambda *args, **kw: datetime(*args, **kw)

            self.cache_manager.save({"data": "expired"}, "expired_test")

        # Create valid cache entry
        self.cache_manager.save({"data": "valid"}, "valid_test")

        # Cleanup should remove expired entry
        cleaned_count = self.cache_manager.cleanup_expired()
        self.assertGreater(cleaned_count, 0)

        # Expired entry should be gone, valid entry should remain
        self.assertIsNone(self.cache_manager.load("expired_test"))
        self.assertEqual(self.cache_manager.load("valid_test"), {"data": "valid"})

    def test_cache_info_detailed(self):
        """Test detailed cache info."""
        # Add some data
        self.cache_manager.save({"data": "1"}, "test1")
        self.cache_manager.save({"data": "2"}, "test2")

        # Get cache info
        info = self.cache_manager.get_cache_info()
        self.assertIsInstance(info, dict)
        self.assertIn("total_files", info)
        self.assertIn("valid_files", info)
        self.assertIn("expired_files", info)
        self.assertIn("total_size_mb", info)
        self.assertIn("max_age_days", info)
        self.assertIn("compression_enabled", info)
        self.assertIn("cache_dir", info)

    def test_cache_path_generation(self):
        """Test cache path generation."""
        key = "test_path_generation"
        cache_path = self.cache_manager._get_cache_path(key)

        self.assertTrue(str(cache_path).endswith(key))
        self.assertTrue(cache_path.parent.exists())

    def test_cache_with_different_data_types(self):
        """Test cache with different data types."""
        # Test with DataFrame
        import pandas as pd

        df_data = pd.DataFrame({"A": [1, 2, 3], "B": [4, 5, 6]})
        self.cache_manager.save(df_data, "dataframe_test")
        result_df = self.cache_manager.load("dataframe_test")
        self.assertIsInstance(result_df, pd.DataFrame)

        # Test with list
        list_data = [1, 2, 3, 4, 5]
        self.cache_manager.save(list_data, "list_test")
        result_list = self.cache_manager.load("list_test")
        self.assertEqual(result_list, list_data)

        # Test with tuple
        tuple_data = (1, 2, 3, 4, 5)
        self.cache_manager.save(tuple_data, "tuple_test")
        result_tuple = self.cache_manager.load("tuple_test")
        self.assertEqual(result_tuple, tuple_data)

        # Test with None
        self.cache_manager.save(None, "none_test")
        result_none = self.cache_manager.load("none_test")
        self.assertIsNone(result_none)

    def test_cache_file_permission_errors(self):
        """Test cache with file permission errors."""
        # Create a read-only directory
        read_only_dir = os.path.join(self.temp_dir, "readonly")
        os.makedirs(read_only_dir, mode=0o444)

        read_only_cache = CacheManager(cache_dir=read_only_dir)

        # Should handle permission errors gracefully
        try:
            read_only_cache.save({"test": "data"}, "permission_test")
        except Exception:
            pass  # Expected to fail

        # Should not crash
        self.assertIsNone(read_only_cache.load("permission_test"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
