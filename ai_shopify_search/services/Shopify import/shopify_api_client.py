#!/usr/bin/env python3
"""
Shopify API Client Module

This module provides API communication and rate limiting functionality for Shopify operations.
Extracted from shopify_import_service.py for better modularity.
"""

import asyncio
import logging
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import aiohttp
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

logger = logging.getLogger(__name__)

# Constants
DEFAULT_RATE_LIMIT = 2.0
DEFAULT_MAX_RETRIES = 3
DEFAULT_RECOVERY_TIMEOUT = 60
DEFAULT_FAILURE_THRESHOLD = 5
DEFAULT_TIMEOUT = 60
DEFAULT_CONNECT_TIMEOUT = 30
DEFAULT_LIMIT_PER_HOST = 30
DEFAULT_CONNECTOR_LIMIT = 100
DEFAULT_DNS_CACHE_TTL = 300

# API Constants
SHOPIFY_API_VERSION = "2024-01"
SHOPIFY_PRODUCTS_ENDPOINT = "/admin/api/{version}/products.json"
SHOPIFY_SHOP_ENDPOINT = "/admin/api/{version}/shop.json"

# Error Messages
ERROR_CONNECTION_FAILED = "Connection test failed: {error}"
ERROR_API_REQUEST_FAILED = "API request failed: {error}"


@dataclass
class ShopifyAPIConfig:
    """Configuration for Shopify API client."""

    rate_limit: float = DEFAULT_RATE_LIMIT
    max_retries: int = DEFAULT_MAX_RETRIES
    timeout: int = DEFAULT_TIMEOUT
    connect_timeout: int = DEFAULT_CONNECT_TIMEOUT
    limit_per_host: int = DEFAULT_LIMIT_PER_HOST
    connector_limit: int = DEFAULT_CONNECTOR_LIMIT
    dns_cache_ttl: int = DEFAULT_DNS_CACHE_TTL


class RateLimiter:
    """Rate limiter for API calls to respect rate limits."""

    def __init__(self, requests_per_second: float = DEFAULT_RATE_LIMIT):
        """
        Initialize rate limiter.

        Args:
            requests_per_second: Maximum requests per second allowed
        """
        self.requests_per_second = requests_per_second
        self.min_interval = 1.0 / requests_per_second
        self.last_request_time = 0

        logger.debug(
            f"Initialized RateLimiter with {requests_per_second} requests per second"
        )

    async def wait_if_needed(self):
        """Wait if needed to respect rate limits."""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time

        if time_since_last < self.min_interval:
            wait_time = self.min_interval - time_since_last
            logger.debug(f"Rate limiting: waiting {wait_time:.2f}s")
            await asyncio.sleep(wait_time)

        self.last_request_time = time.time()


class CircuitBreaker:
    """Circuit breaker pattern for API calls to handle failures gracefully."""

    def __init__(
        self,
        failure_threshold: int = DEFAULT_FAILURE_THRESHOLD,
        recovery_timeout: int = DEFAULT_RECOVERY_TIMEOUT,
    ):
        """
        Initialize circuit breaker.

        Args:
            failure_threshold: Number of failures before opening circuit
            recovery_timeout: Time in seconds before attempting recovery
        """
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failure_count = 0
        self.last_failure_time = 0
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN

        logger.debug(f"Initialized CircuitBreaker with threshold {failure_threshold}")

    def can_execute(self) -> bool:
        """
        Check if the circuit breaker allows execution.

        Returns:
            True if execution is allowed, False otherwise
        """
        if self.state == "CLOSED":
            return True
        elif self.state == "OPEN":
            if time.time() - self.last_failure_time >= self.recovery_timeout:
                self.state = "HALF_OPEN"
                logger.info("Circuit breaker transitioning to HALF_OPEN")
                return True
            return False
        elif self.state == "HALF_OPEN":
            return True

        return False

    def on_success(self):
        """Record a successful execution."""
        if self.state == "HALF_OPEN":
            self.state = "CLOSED"
            logger.info("Circuit breaker transitioning to CLOSED")

        self.failure_count = 0

    def on_failure(self):
        """Record a failed execution."""
        self.failure_count += 1
        self.last_failure_time = time.time()

        if self.failure_count >= self.failure_threshold:
            self.state = "OPEN"
            logger.warning(
                f"Circuit breaker opened after {self.failure_count} failures"
            )


class ShopifyAPIClient:
    """
    Client for Shopify API communication with rate limiting and error handling.

    Provides a robust interface for communicating with Shopify APIs.
    """

    def __init__(self, config: Optional[ShopifyAPIConfig] = None):
        """
        Initialize the Shopify API client.

        Args:
            config: Configuration for the API client
        """
        self.config = config or ShopifyAPIConfig()
        self.rate_limiter = RateLimiter(self.config.rate_limit)
        self.circuit_breaker = CircuitBreaker()
        self.session: Optional[aiohttp.ClientSession] = None

        logger.info("Initialized ShopifyAPIClient")

    async def __aenter__(self):
        """Async context manager entry."""
        await self._create_session()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self._close_session()

    async def _create_session(self):
        """Create aiohttp session with proper configuration."""
        timeout = aiohttp.ClientTimeout(
            total=self.config.timeout, connect=self.config.connect_timeout
        )

        connector = aiohttp.TCPConnector(
            limit_per_host=self.config.limit_per_host,
            limit=self.config.connector_limit,
            ttl_dns_cache=self.config.dns_cache_ttl,
        )

        self.session = aiohttp.ClientSession(timeout=timeout, connector=connector)

        logger.debug("Created aiohttp session")

    async def _close_session(self):
        """Close aiohttp session."""
        if self.session:
            await self.session.close()
            self.session = None
            logger.debug("Closed aiohttp session")

    @retry(
        stop=stop_after_attempt(DEFAULT_MAX_RETRIES),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        retry=retry_if_exception_type(
            (
                aiohttp.ClientError,
                asyncio.TimeoutError,
                aiohttp.ClientConnectorCertificateError,
            )
        ),
    )
    async def _make_api_request(
        self, url: str, headers: Dict[str, str]
    ) -> aiohttp.ClientResponse:
        """
        Make an API request with retry logic and rate limiting.

        Args:
            url: API endpoint URL
            headers: Request headers

        Returns:
            aiohttp.ClientResponse object

        Raises:
            aiohttp.ClientError: If the request fails
        """
        if not self.circuit_breaker.can_execute():
            raise aiohttp.ClientError("Circuit breaker is open")

        if not self.session:
            await self._create_session()

        # Rate limiting
        await self.rate_limiter.wait_if_needed()

        try:
            logger.debug(f"Making API request to: {url}")
            response = await self.session.get(url, headers=headers)

            if response.status >= 400:
                error_text = await response.text()
                logger.error(
                    f"API request failed with status {response.status}: {error_text}"
                )
                self.circuit_breaker.on_failure()
                raise aiohttp.ClientError(
                    f"API request failed: {response.status} - {error_text}"
                )

            self.circuit_breaker.on_success()
            return response

        except Exception as e:
            logger.error(f"API request failed: {e}")
            self.circuit_breaker.on_failure()
            raise

    async def test_connection(
        self, store_url: str, access_token: str
    ) -> Dict[str, Any]:
        """
        Test connection to Shopify store.

        Args:
            store_url: Shopify store URL
            access_token: Shopify access token

        Returns:
            Dictionary with connection test results
        """
        try:
            # Normalize store URL
            if not store_url.startswith(("http://", "https://")):
                store_url = f"https://{store_url}"

            # Remove trailing slash
            store_url = store_url.rstrip("/")

            # Test shop endpoint
            shop_endpoint = SHOPIFY_SHOP_ENDPOINT.format(version=SHOPIFY_API_VERSION)
            url = f"{store_url}{shop_endpoint}"

            headers = {
                "X-Shopify-Access-Token": access_token,
                "Content-Type": "application/json",
            }

            response = await self._make_api_request(url, headers)
            shop_data = await response.json()

            shop_info = shop_data.get("shop", {})
            shop_name = shop_info.get("name", "Unknown Store")

            logger.info(f"Successfully connected to Shopify store: {shop_name}")

            return {
                "success": True,
                "shop_name": shop_name,
                "shop_domain": shop_info.get("domain"),
                "shop_email": shop_info.get("email"),
                "shop_plan": shop_info.get("plan_name"),
                "shop_country": shop_info.get("country"),
                "shop_currency": shop_info.get("currency"),
            }

        except Exception as e:
            error_msg = ERROR_CONNECTION_FAILED.format(error=str(e))
            logger.error(error_msg)
            return {"success": False, "error": error_msg, "shop_name": None}

    async def get_products(
        self, store_url: str, access_token: str, limit: int = 250
    ) -> List[Dict[str, Any]]:
        """
        Get products from Shopify store.

        Args:
            store_url: Shopify store URL
            access_token: Shopify access token
            limit: Maximum number of products to retrieve

        Returns:
            List of product dictionaries
        """
        try:
            # Normalize store URL
            if not store_url.startswith(("http://", "https://")):
                store_url = f"https://{store_url}"
            store_url = store_url.rstrip("/")

            # Build products endpoint
            products_endpoint = SHOPIFY_PRODUCTS_ENDPOINT.format(
                version=SHOPIFY_API_VERSION
            )
            url = f"{store_url}{products_endpoint}?limit={limit}"

            headers = {
                "X-Shopify-Access-Token": access_token,
                "Content-Type": "application/json",
            }

            response = await self._make_api_request(url, headers)
            products_data = await response.json()

            products = products_data.get("products", [])
            logger.info(f"Retrieved {len(products)} products from Shopify store")

            return products

        except Exception as e:
            logger.error(f"Failed to get products: {e}")
            return []

    async def count_products(self, store_url: str, access_token: str) -> Dict[str, Any]:
        """
        Count products in Shopify store.

        Args:
            store_url: Shopify store URL
            access_token: Shopify access token

        Returns:
            Dictionary with product count information
        """
        try:
            # Normalize store URL
            if not store_url.startswith(("http://", "https://")):
                store_url = f"https://{store_url}"
            store_url = store_url.rstrip("/")

            # Build products endpoint with limit=1 to get count
            products_endpoint = SHOPIFY_PRODUCTS_ENDPOINT.format(
                version=SHOPIFY_API_VERSION
            )
            url = f"{store_url}{products_endpoint}?limit=1"

            headers = {
                "X-Shopify-Access-Token": access_token,
                "Content-Type": "application/json",
            }

            response = await self._make_api_request(url, headers)

            # Get total count from headers
            total_count = int(
                response.headers.get("X-Shopify-Shop-Api-Call-Limit", "0").split("/")[1]
            )

            logger.info(f"Shopify store has {total_count} products")

            return {"success": True, "total_count": total_count, "store_url": store_url}

        except Exception as e:
            logger.error(f"Failed to count products: {e}")
            return {"success": False, "error": str(e), "total_count": 0}

    def get_rate_limiter_stats(self) -> Dict[str, Any]:
        """
        Get rate limiter statistics.

        Returns:
            Dictionary with rate limiter statistics
        """
        return {
            "requests_per_second": self.rate_limiter.requests_per_second,
            "min_interval": self.rate_limiter.min_interval,
            "last_request_time": self.rate_limiter.last_request_time,
        }

    def get_circuit_breaker_stats(self) -> Dict[str, Any]:
        """
        Get circuit breaker statistics.

        Returns:
            Dictionary with circuit breaker statistics
        """
        return {
            "state": self.circuit_breaker.state,
            "failure_count": self.circuit_breaker.failure_count,
            "failure_threshold": self.circuit_breaker.failure_threshold,
            "last_failure_time": self.circuit_breaker.last_failure_time,
        }
