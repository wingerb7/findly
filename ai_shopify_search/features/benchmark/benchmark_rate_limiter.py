#!/usr/bin/env python3
"""
Benchmark Rate Limiter Module

This module provides rate limiting and throttling functionality for benchmark operations.
Extracted from enhanced_benchmark_search.py for better modularity.
"""

import asyncio
import logging
import time
from dataclasses import dataclass
from typing import Tuple

logger = logging.getLogger(__name__)

# Constants
DEFAULT_MAX_REQUESTS_PER_WINDOW = 50
DEFAULT_RATE_LIMIT_WINDOW_SECONDS = 3600
DEFAULT_RETRY_DELAY = 5.0


@dataclass
class RateLimitConfig:
    """Configuration for rate limiting."""

    max_requests: int = DEFAULT_MAX_REQUESTS_PER_WINDOW
    window_seconds: int = DEFAULT_RATE_LIMIT_WINDOW_SECONDS
    retry_delay: float = DEFAULT_RETRY_DELAY


class BenchmarkRateLimiter:
    """
    Rate limiter for benchmark operations to prevent API overload.

    Provides rate limiting functionality with configurable windows and request limits.
    """

    def __init__(
        self,
        max_requests: int = DEFAULT_MAX_REQUESTS_PER_WINDOW,
        window_seconds: int = DEFAULT_RATE_LIMIT_WINDOW_SECONDS,
    ):
        """
        Initialize the rate limiter.

        Args:
            max_requests: Maximum number of requests allowed per window
            window_seconds: Time window in seconds for rate limiting
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = []
        self._lock = asyncio.Lock()

        logger.info(
            f"Initialized BenchmarkRateLimiter with {max_requests} requests per {window_seconds}s window"
        )

    async def check_rate_limit(self) -> Tuple[bool, float]:
        """
        Check if a request can be made within rate limits.

        Returns:
            Tuple of (can_proceed, wait_time_seconds)
        """
        async with self._lock:
            current_time = time.time()

            # Remove old requests outside the window
            self.requests = [
                req_time
                for req_time in self.requests
                if current_time - req_time < self.window_seconds
            ]

            # Check if we can make a new request
            if len(self.requests) < self.max_requests:
                self.requests.append(current_time)
                logger.debug(
                    f"Rate limit check passed. {len(self.requests)}/{self.max_requests} requests used"
                )
                return True, 0.0

            # Calculate wait time
            oldest_request = min(self.requests)
            wait_time = self.window_seconds - (current_time - oldest_request)

            logger.warning(
                f"Rate limit exceeded. Wait {wait_time:.2f}s before next request"
            )
            return False, max(0.0, wait_time)

    async def wait_if_needed(self) -> None:
        """
        Wait if rate limit is exceeded.

        This method will block until a request can be made within rate limits.
        """
        can_proceed, wait_time = await self.check_rate_limit()

        if not can_proceed and wait_time > 0:
            logger.info(f"Rate limit exceeded. Waiting {wait_time:.2f} seconds...")
            await asyncio.sleep(wait_time)

            # Try again after waiting
            can_proceed, _ = await self.check_rate_limit()
            if not can_proceed:
                logger.error("Rate limit still exceeded after waiting")
                raise Exception("Rate limit exceeded even after waiting")

    def get_current_usage(self) -> Tuple[int, int]:
        """
        Get current rate limit usage.

        Returns:
            Tuple of (current_requests, max_requests)
        """
        current_time = time.time()
        active_requests = [
            req_time
            for req_time in self.requests
            if current_time - req_time < self.window_seconds
        ]
        return len(active_requests), self.max_requests

    def reset(self) -> None:
        """Reset the rate limiter by clearing all request history."""
        self.requests.clear()
        logger.info("Rate limiter reset")

    def get_stats(self) -> dict:
        """
        Get rate limiter statistics.

        Returns:
            Dictionary with rate limiter statistics
        """
        current_usage, max_requests = self.get_current_usage()
        return {
            "current_requests": current_usage,
            "max_requests": max_requests,
            "window_seconds": self.window_seconds,
            "usage_percentage": (
                (current_usage / max_requests) * 100 if max_requests > 0 else 0
            ),
        }
