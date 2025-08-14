#!/usr/bin/env python3
"""
Price Statistics Module

This module provides price statistics calculation for the price intent system.
"""

import logging
import statistics
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from ai_shopify_search.core.database import get_db
from ai_shopify_search.core.models import Product

logger = logging.getLogger(__name__)

# Constants
FALLBACK_PRICES = {"min": 10, "max": 500, "median": 50, "budget": 50, "premium": 150}


class PriceStatistics:
    """
    Calculator for price statistics.

    Provides methods for calculating price statistics from product data.
    """

    def __init__(self):
        """Initialize the price statistics calculator."""
        logger.info("Initialized PriceStatistics")

    def get_store_price_statistics(
        self, store_id: Optional[str] = None, db: Optional[Session] = None
    ) -> Dict[str, float]:
        """
        Load store price statistics using SQLAlchemy.

        Returns:
            Dictionary with price statistics
        """
        try:
            local_db = db or next(get_db())
            query = local_db.query(Product.price).filter(
                Product.price > 0, Product.price.isnot(None)
            )
            if store_id:
                query = query.filter(Product.store_id == store_id)
            products = query.all()

            prices = [
                float(product.price)
                for product in products
                if product.price is not None
            ]

            if not prices:
                logger.warning("No valid prices found, using fallback values")
                return FALLBACK_PRICES.copy()

            return self._calculate_statistics(prices)

        except Exception as e:
            logger.error(f"Error loading price statistics: {e}")
            return FALLBACK_PRICES.copy()

    def _calculate_statistics(self, prices: List[float]) -> Dict[str, float]:
        """
        Calculate statistics from a list of prices.

        Args:
            prices: List of price values

        Returns:
            Dictionary with calculated statistics
        """
        try:
            if not prices:
                return FALLBACK_PRICES.copy()

            prices.sort()

            # Basic statistics
            min_price = min(prices)
            max_price = max(prices)
            median_price = statistics.median(prices)

            # Calculate quartiles for budget and premium
            quartiles = statistics.quantiles(prices, n=4)
            budget_price = (
                quartiles[0] * 1.5 if len(quartiles) > 0 else median_price * 0.5
            )
            premium_price = (
                quartiles[2] * 1.2 if len(quartiles) > 2 else median_price * 1.5
            )

            return {
                "min": min_price,
                "max": max_price,
                "median": median_price,
                "budget": budget_price,
                "premium": premium_price,
                "mean": statistics.mean(prices),
                "std_dev": statistics.stdev(prices) if len(prices) > 1 else 0.0,
            }

        except Exception as e:
            logger.error(f"Error calculating statistics: {e}")
            return FALLBACK_PRICES.copy()

    def get_price_distribution(
        self, prices: List[float], bins: int = 10
    ) -> Dict[str, int]:
        """
        Calculate price distribution across bins.

        Args:
            prices: List of price values
            bins: Number of bins for distribution

        Returns:
            Dictionary with price distribution
        """
        try:
            if not prices:
                return {}

            min_price = min(prices)
            max_price = max(prices)

            if min_price == max_price:
                return {f"bin_0": len(prices)}

            bin_size = (max_price - min_price) / bins
            distribution = {}

            for price in prices:
                bin_index = min(int((price - min_price) / bin_size), bins - 1)
                bin_key = f"bin_{bin_index}"
                distribution[bin_key] = distribution.get(bin_key, 0) + 1

            return distribution

        except Exception as e:
            logger.error(f"Error calculating price distribution: {e}")
            return {}

    def get_price_percentiles(self, prices: List[float]) -> Dict[str, float]:
        """
        Calculate price percentiles.

        Args:
            prices: List of price values

        Returns:
            Dictionary with price percentiles
        """
        try:
            if not prices:
                return {}

            prices.sort()

            percentiles = {
                "p10": (
                    statistics.quantiles(prices, n=10)[0]
                    if len(prices) >= 10
                    else prices[0]
                ),
                "p25": (
                    statistics.quantiles(prices, n=4)[0]
                    if len(prices) >= 4
                    else prices[0]
                ),
                "p50": statistics.median(prices),
                "p75": (
                    statistics.quantiles(prices, n=4)[2]
                    if len(prices) >= 4
                    else prices[-1]
                ),
                "p90": (
                    statistics.quantiles(prices, n=10)[8]
                    if len(prices) >= 10
                    else prices[-1]
                ),
            }

            return percentiles

        except Exception as e:
            logger.error(f"Error calculating price percentiles: {e}")
            return {}

    def get_price_ranges(self, prices: List[float]) -> Dict[str, Dict[str, float]]:
        """
        Calculate price ranges for different categories.

        Args:
            prices: List of price values

        Returns:
            Dictionary with price ranges
        """
        try:
            if not prices:
                return {}

            stats = self._calculate_statistics(prices)
            percentiles = self.get_price_percentiles(prices)

            ranges = {
                "budget": {
                    "min": 0,
                    "max": stats.get("budget", percentiles.get("p25", 50)),
                },
                "mid_range": {
                    "min": stats.get("budget", percentiles.get("p25", 50)),
                    "max": stats.get("premium", percentiles.get("p75", 150)),
                },
                "premium": {
                    "min": stats.get("premium", percentiles.get("p75", 150)),
                    "max": stats.get("max", 1000),
                },
            }

            return ranges

        except Exception as e:
            logger.error(f"Error calculating price ranges: {e}")
            return {}

    def get_price_insights(self, prices: List[float]) -> Dict[str, any]:
        """
        Get comprehensive price insights.

        Args:
            prices: List of price values

        Returns:
            Dictionary with price insights
        """
        try:
            if not prices:
                return {"error": "No prices provided"}

            stats = self._calculate_statistics(prices)
            percentiles = self.get_price_percentiles(prices)
            distribution = self.get_price_distribution(prices)
            ranges = self.get_price_ranges(prices)

            insights = {
                "basic_stats": stats,
                "percentiles": percentiles,
                "distribution": distribution,
                "ranges": ranges,
                "count": len(prices),
                "price_spread": stats.get("max", 0) - stats.get("min", 0),
                "price_variability": (
                    stats.get("std_dev", 0) / stats.get("mean", 1)
                    if stats.get("mean", 0) > 0
                    else 0
                ),
            }

            return insights

        except Exception as e:
            logger.error(f"Error calculating price insights: {e}")
            return {"error": str(e)}

    def get_store_statistics_fallback(self) -> Dict[str, float]:
        """
        Get fallback price statistics.

        Returns:
            Dictionary with fallback price statistics
        """
        return FALLBACK_PRICES.copy()
