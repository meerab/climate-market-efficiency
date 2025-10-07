"""
Caching utilities for the Climate→Market Risk Research System.

This module provides efficient caching mechanisms for API responses and
processed data to avoid redundant requests and improve performance.
"""

import pickle
import hashlib
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Any, Optional, Union
from datetime import datetime, timedelta
import json

from .logging import get_logger


class CacheManager:
    """
    Manages data caching with automatic expiration and compression.
    
    Features:
    - Automatic cache key generation
    - Data compression for large datasets
    - Cache expiration based on data age
    - Support for different data types (DataFrame, dict, etc.)
    """
    
    def __init__(
        self,
        cache_dir: Union[str, Path],
        max_age_days: int = 7,
        compress: bool = True
    ):
        """
        Initialize cache manager.
        
        Parameters
        ----------
        cache_dir : str or Path
            Directory to store cache files.
        max_age_days : int
            Maximum age of cached data in days before expiration.
        compress : bool
            Whether to compress cached data.
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        self.max_age_days = max_age_days
        self.compress = compress
        self.logger = get_logger("cache")
        
        self.logger.info(f"Cache manager initialized: {self.cache_dir}")
    
    def _get_cache_path(self, key: str) -> Path:
        """
        Get file path for cache key.
        
        Parameters
        ----------
        key : str
            Cache key.
            
        Returns
        -------
        Path
            Full path to cache file.
        """
        # Create hash of key for filename
        key_hash = hashlib.md5(key.encode()).hexdigest()
        return self.cache_dir / f"{key_hash}.pkl"
    
    def _is_expired(self, cache_path: Path) -> bool:
        """
        Check if cache file is expired.
        
        Parameters
        ----------
        cache_path : Path
            Path to cache file.
            
        Returns
        -------
        bool
            True if expired, False otherwise.
        """
        if not cache_path.exists():
            return True
        
        file_age = datetime.now() - datetime.fromtimestamp(cache_path.stat().st_mtime)
        return file_age > timedelta(days=self.max_age_days)
    
    def save(
        self,
        data: Any,
        key: str,
        metadata: Optional[dict] = None
    ) -> None:
        """
        Save data to cache.
        
        Parameters
        ----------
        data : Any
            Data to cache.
        key : str
            Cache key.
        metadata : dict, optional
            Additional metadata to store with data.
        """
        cache_path = self._get_cache_path(key)
        
        try:
            cache_data = {
                'data': data,
                'metadata': metadata or {},
                'timestamp': datetime.now().isoformat(),
                'key': key
            }
            
            with open(cache_path, 'wb') as f:
                if self.compress:
                    import gzip
                    with gzip.GzipFile(fileobj=f, mode='wb') as gz:
                        pickle.dump(cache_data, gz, protocol=pickle.HIGHEST_PROTOCOL)
                else:
                    pickle.dump(cache_data, f, protocol=pickle.HIGHEST_PROTOCOL)
            
            self.logger.debug(f"Saved data to cache: {key}")
            
        except Exception as e:
            self.logger.error(f"Failed to save to cache {key}: {e}")
            # Remove corrupted cache file
            if cache_path.exists():
                cache_path.unlink()
    
    def load(self, key: str) -> Optional[Any]:
        """
        Load data from cache.
        
        Parameters
        ----------
        key : str
            Cache key.
            
        Returns
        -------
        Any or None
            Cached data if available and not expired, None otherwise.
        """
        cache_path = self._get_cache_path(key)
        
        if not cache_path.exists():
            return None
        
        if self._is_expired(cache_path):
            self.logger.debug(f"Cache expired for key: {key}")
            cache_path.unlink()
            return None
        
        try:
            with open(cache_path, 'rb') as f:
                if self.compress:
                    import gzip
                    with gzip.GzipFile(fileobj=f, mode='rb') as gz:
                        cache_data = pickle.load(gz)
                else:
                    cache_data = pickle.load(f)
            
            # Verify key matches
            if cache_data.get('key') != key:
                self.logger.warning(f"Cache key mismatch for {key}")
                return None
            
            self.logger.debug(f"Loaded data from cache: {key}")
            return cache_data['data']
            
        except Exception as e:
            self.logger.error(f"Failed to load from cache {key}: {e}")
            # Remove corrupted cache file
            if cache_path.exists():
                cache_path.unlink()
            return None
    
    def get_metadata(self, key: str) -> Optional[dict]:
        """
        Get metadata for cached data.
        
        Parameters
        ----------
        key : str
            Cache key.
            
        Returns
        -------
        dict or None
            Metadata if available, None otherwise.
        """
        cache_path = self._get_cache_path(key)
        
        if not cache_path.exists() or self._is_expired(cache_path):
            return None
        
        try:
            with open(cache_path, 'rb') as f:
                if self.compress:
                    import gzip
                    with gzip.GzipFile(fileobj=f, mode='rb') as gz:
                        cache_data = pickle.load(gz)
                else:
                    cache_data = pickle.load(f)
            
            return cache_data.get('metadata', {})
            
        except Exception as e:
            self.logger.error(f"Failed to load metadata for {key}: {e}")
            return None
    
    def exists(self, key: str) -> bool:
        """
        Check if cache entry exists and is not expired.
        
        Parameters
        ----------
        key : str
            Cache key.
            
        Returns
        -------
        bool
            True if valid cache entry exists, False otherwise.
        """
        cache_path = self._get_cache_path(key)
        return cache_path.exists() and not self._is_expired(cache_path)
    
    def remove(self, key: str) -> bool:
        """
        Remove cache entry.
        
        Parameters
        ----------
        key : str
            Cache key.
            
        Returns
        -------
        bool
            True if removed successfully, False otherwise.
        """
        cache_path = self._get_cache_path(key)
        
        if cache_path.exists():
            try:
                cache_path.unlink()
                self.logger.debug(f"Removed cache entry: {key}")
                return True
            except Exception as e:
                self.logger.error(f"Failed to remove cache entry {key}: {e}")
                return False
        
        return True
    
    def clear(self) -> int:
        """
        Clear all cache entries.
        
        Returns
        -------
        int
            Number of files removed.
        """
        removed_count = 0
        
        for cache_file in self.cache_dir.glob("*.pkl"):
            try:
                cache_file.unlink()
                removed_count += 1
            except Exception as e:
                self.logger.error(f"Failed to remove cache file {cache_file}: {e}")
        
        self.logger.info(f"Cleared {removed_count} cache entries")
        return removed_count
    
    def get_cache_info(self) -> dict:
        """
        Get information about cache status.
        
        Returns
        -------
        dict
            Cache information including size, file count, etc.
        """
        cache_files = list(self.cache_dir.glob("*.pkl"))
        
        total_size = sum(f.stat().st_size for f in cache_files)
        valid_files = sum(1 for f in cache_files if not self._is_expired(f))
        
        return {
            'cache_dir': str(self.cache_dir),
            'total_files': len(cache_files),
            'valid_files': valid_files,
            'expired_files': len(cache_files) - valid_files,
            'total_size_mb': total_size / (1024 * 1024),
            'max_age_days': self.max_age_days,
            'compression_enabled': self.compress
        }
    
    def cleanup_expired(self) -> int:
        """
        Remove expired cache entries.
        
        Returns
        -------
        int
            Number of expired files removed.
        """
        removed_count = 0
        
        for cache_file in self.cache_dir.glob("*.pkl"):
            if self._is_expired(cache_file):
                try:
                    cache_file.unlink()
                    removed_count += 1
                except Exception as e:
                    self.logger.error(f"Failed to remove expired cache file {cache_file}: {e}")
        
        if removed_count > 0:
            self.logger.info(f"Cleaned up {removed_count} expired cache entries")
        
        return removed_count
