#!/usr/bin/env python3
"""
Benchmark Cache Module

This module provides caching functionality for benchmark operations.
Extracted from enhanced_benchmark_search.py for better modularity.
"""

import hashlib
import json
import logging
import time
from dataclasses import dataclass
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)

# Constants
DEFAULT_CACHE_TTL_SECONDS = 3600
DEFAULT_CACHE_KEY_PREFIX = "benchmark"


@dataclass
class CacheConfig:
    """Configuration for caching."""

    ttl_seconds: int = DEFAULT_CACHE_TTL_SECONDS
    key_prefix: str = DEFAULT_CACHE_KEY_PREFIX


class BenchmarkCache:
    """
    Cache for benchmark operations to avoid redundant API calls.

    Provides in-memory caching with TTL support for benchmark results.
    """

    def __init__(self, ttl_seconds: int = DEFAULT_CACHE_TTL_SECONDS):
        """
        Initialize the cache.

        Args:
            ttl_seconds: Time-to-live for cached items in seconds
        """
        self.ttl_seconds = ttl_seconds
        self._cache: Dict[str, Dict[str, Any]] = {}

        logger.info(f"Initialized BenchmarkCache with {ttl_seconds}s TTL")

    def _generate_cache_key(self, query: str, endpoint: str) -> str:
        """
        Generate a unique cache key for a query and endpoint combination.

        Args:
            query: Search query
            endpoint: API endpoint

        Returns:
            Unique cache key
        """
        # Create a hash of the query and endpoint
        key_data = f"{query}:{endpoint}"
        key_hash = hashlib.md5(key_data.encode("utf-8")).hexdigest()
        return f"{DEFAULT_CACHE_KEY_PREFIX}:{key_hash}"

    def _is_expired(self, timestamp: float) -> bool:
        """
        Check if a cached item is expired.

        Args:
            timestamp: Timestamp when item was cached

        Returns:
            True if expired, False otherwise
        """
        return time.time() - timestamp > self.ttl_seconds

    def get(self, query: str, endpoint: str) -> Optional[Dict[str, Any]]:
        """
        Get a cached item.

        Args:
            query: Search query
            endpoint: API endpoint

        Returns:
            Cached data if found and not expired, None otherwise
        """
        cache_key = self._generate_cache_key(query, endpoint)

        if cache_key not in self._cache:
            logger.debug(f"Cache miss for key: {cache_key}")
            return None

        cached_item = self._cache[cache_key]

        # Check if expired
        if self._is_expired(cached_item["timestamp"]):
            logger.debug(f"Cache expired for key: {cache_key}")
            del self._cache[cache_key]
            return None

        logger.debug(f"Cache hit for key: {cache_key}")
        return cached_item["data"]

    def set(self, query: str, endpoint: str, data: Dict[str, Any]) -> None:
        """
        Cache an item.

        Args:
            query: Search query
            endpoint: API endpoint
            data: Data to cache
        """
        cache_key = self._generate_cache_key(query, endpoint)

        self._cache[cache_key] = {
            "data": data,
            "timestamp": time.time(),
            "query": query,
            "endpoint": endpoint,
        }

        logger.debug(f"Cached data for key: {cache_key}")

    def clear(self) -> None:
        """Clear all cached items."""
        cache_size = len(self._cache)
        self._cache.clear()
        logger.info(f"Cleared {cache_size} cached items")

    def clear_expired(self) -> None:
        """Clear expired items from cache."""
        expired_keys = []
        current_time = time.time()

        for key, item in self._cache.items():
            if current_time - item["timestamp"] > self.ttl_seconds:
                expired_keys.append(key)

        for key in expired_keys:
            del self._cache[key]

        if expired_keys:
            logger.info(f"Cleared {len(expired_keys)} expired items from cache")

    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.

        Returns:
            Dictionary with cache statistics
        """
        current_time = time.time()
        total_items = len(self._cache)
        expired_items = sum(
            1
            for item in self._cache.values()
            if current_time - item["timestamp"] > self.ttl_seconds
        )
        active_items = total_items - expired_items

        return {
            "total_items": total_items,
            "active_items": active_items,
            "expired_items": expired_items,
            "ttl_seconds": self.ttl_seconds,
            "cache_size_mb": self._estimate_cache_size(),
        }

    def _estimate_cache_size(self) -> float:
        """
        Estimate cache size in MB.

        Returns:
            Estimated cache size in MB
        """
        try:
            # Convert cache to JSON string and estimate size
            cache_json = json.dumps(self._cache, default=str)
            size_bytes = len(cache_json.encode("utf-8"))
            return round(size_bytes / (1024 * 1024), 2)
        except Exception:
            return 0.0

    def get_cache_keys(self) -> list:
        """
        Get all cache keys.

        Returns:
            List of cache keys
        """
        return list(self._cache.keys())

    def remove_item(self, query: str, endpoint: str) -> bool:
        """
        Remove a specific item from cache.

        Args:
            query: Search query
            endpoint: API endpoint

        Returns:
            True if item was removed, False if not found
        """
        cache_key = self._generate_cache_key(query, endpoint)

        if cache_key in self._cache:
            del self._cache[cache_key]
            logger.debug(f"Removed item from cache: {cache_key}")
            return True

        return False
