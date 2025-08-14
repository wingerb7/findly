#!/usr/bin/env python3
"""
Store Performance Metrics Module

This module provides performance metrics calculation functionality for stores.
Extracted from store_profile.py for better modularity.
"""

import logging
import statistics
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Constants
DEFAULT_PERFORMANCE_THRESHOLDS = {
    "search_score": 0.6,
    "fallback_usage": 0.3,
    "data_quality": 0.7,
}


@dataclass
class PerformanceMetrics:
    """Represents performance metrics for a store."""

    avg_search_score: float
    avg_response_time: float
    cache_hit_rate: float
    conversion_rate: float
    price_filter_usage_rate: float
    fallback_usage_rate: float
    avg_price_coherence: float
    avg_diversity_score: float
    avg_conversion_potential: float


class StorePerformanceMetricsCalculator:
    """
    Calculator for store performance metrics.

    Provides comprehensive analysis of store performance and search behavior.
    """

    def __init__(self):
        """Initialize the store performance metrics calculator."""
        logger.info("Initialized StorePerformanceMetricsCalculator")

    def calculate_performance_metrics(
        self, store_id: str, performance_data: List[Dict[str, Any]]
    ) -> PerformanceMetrics:
        """
        Calculate comprehensive performance metrics for a store.

        Args:
            store_id: Store identifier
            performance_data: List of performance data points

        Returns:
            PerformanceMetrics object with calculated metrics
        """
        try:
            if not performance_data:
                logger.warning(
                    f"No performance data provided for store {store_id}, creating empty metrics"
                )
                return self._create_empty_performance_metrics()

            # Calculate search scores
            search_scores = [
                item.get("search_score", 0.0)
                for item in performance_data
                if item.get("search_score") is not None
            ]
            avg_search_score = statistics.mean(search_scores) if search_scores else 0.0

            # Calculate response times
            response_times = [
                item.get("response_time", 0.0)
                for item in performance_data
                if item.get("response_time") is not None
            ]
            avg_response_time = (
                statistics.mean(response_times) if response_times else 0.0
            )

            # Calculate cache hit rate
            cache_hits = sum(
                1 for item in performance_data if item.get("cache_hit", False)
            )
            cache_hit_rate = (
                cache_hits / len(performance_data) if performance_data else 0.0
            )

            # Calculate conversion rate
            conversions = sum(
                1 for item in performance_data if item.get("conversion", False)
            )
            conversion_rate = (
                conversions / len(performance_data) if performance_data else 0.0
            )

            # Calculate price filter usage rate
            price_filter_usage = sum(
                1
                for item in performance_data
                if item.get("price_filter_applied", False)
            )
            price_filter_usage_rate = (
                price_filter_usage / len(performance_data) if performance_data else 0.0
            )

            # Calculate fallback usage rate
            fallback_usage = sum(
                1 for item in performance_data if item.get("fallback_used", False)
            )
            fallback_usage_rate = (
                fallback_usage / len(performance_data) if performance_data else 0.0
            )

            # Calculate price coherence
            price_coherences = [
                item.get("price_coherence", 0.0)
                for item in performance_data
                if item.get("price_coherence") is not None
            ]
            avg_price_coherence = (
                statistics.mean(price_coherences) if price_coherences else 0.0
            )

            # Calculate diversity scores
            diversity_scores = [
                item.get("diversity_score", 0.0)
                for item in performance_data
                if item.get("diversity_score") is not None
            ]
            avg_diversity_score = (
                statistics.mean(diversity_scores) if diversity_scores else 0.0
            )

            # Calculate conversion potential
            conversion_potentials = [
                item.get("conversion_potential", 0.0)
                for item in performance_data
                if item.get("conversion_potential") is not None
            ]
            avg_conversion_potential = (
                statistics.mean(conversion_potentials) if conversion_potentials else 0.0
            )

            metrics = PerformanceMetrics(
                avg_search_score=avg_search_score,
                avg_response_time=avg_response_time,
                cache_hit_rate=cache_hit_rate,
                conversion_rate=conversion_rate,
                price_filter_usage_rate=price_filter_usage_rate,
                fallback_usage_rate=fallback_usage_rate,
                avg_price_coherence=avg_price_coherence,
                avg_diversity_score=avg_diversity_score,
                avg_conversion_potential=avg_conversion_potential,
            )

            logger.debug(
                f"Calculated performance metrics for store {store_id}: "
                f"avg_search_score={avg_search_score:.3f}, "
                f"avg_response_time={avg_response_time:.3f}s, "
                f"cache_hit_rate={cache_hit_rate:.3f}"
            )

            return metrics

        except Exception as e:
            logger.error(
                f"Failed to calculate performance metrics for store {store_id}: {e}"
            )
            return self._create_empty_performance_metrics()

    def _create_empty_performance_metrics(self) -> PerformanceMetrics:
        """
        Create empty performance metrics.

        Returns:
            Empty PerformanceMetrics object
        """
        return PerformanceMetrics(
            avg_search_score=0.0,
            avg_response_time=0.0,
            cache_hit_rate=0.0,
            conversion_rate=0.0,
            price_filter_usage_rate=0.0,
            fallback_usage_rate=0.0,
            avg_price_coherence=0.0,
            avg_diversity_score=0.0,
            avg_conversion_potential=0.0,
        )

    def calculate_performance_trends(
        self, performance_data: List[Dict[str, Any]], time_window_days: int = 30
    ) -> Dict[str, Any]:
        """
        Calculate performance trends over time.

        Args:
            performance_data: List of performance data points
            time_window_days: Number of days to analyze

        Returns:
            Dictionary with performance trends
        """
        try:
            if not performance_data:
                return {"trends": "No data available"}

            # Filter data by time window
            cutoff_date = datetime.now() - timedelta(days=time_window_days)
            recent_data = [
                item
                for item in performance_data
                if item.get("timestamp") and item["timestamp"] >= cutoff_date
            ]

            if not recent_data:
                return {"trends": "No recent data available"}

            # Calculate trends for key metrics
            trends = {}

            # Search score trend
            search_scores = [
                item.get("search_score", 0.0)
                for item in recent_data
                if item.get("search_score") is not None
            ]
            if search_scores:
                trends["search_score_trend"] = self._calculate_trend_direction(
                    search_scores
                )

            # Response time trend
            response_times = [
                item.get("response_time", 0.0)
                for item in recent_data
                if item.get("response_time") is not None
            ]
            if response_times:
                trends["response_time_trend"] = self._calculate_trend_direction(
                    response_times, reverse=True
                )

            # Cache hit rate trend
            cache_hit_rates = [
                1.0 if item.get("cache_hit", False) else 0.0 for item in recent_data
            ]
            if cache_hit_rates:
                trends["cache_hit_rate_trend"] = self._calculate_trend_direction(
                    cache_hit_rates
                )

            # Conversion rate trend
            conversion_rates = [
                1.0 if item.get("conversion", False) else 0.0 for item in recent_data
            ]
            if conversion_rates:
                trends["conversion_rate_trend"] = self._calculate_trend_direction(
                    conversion_rates
                )

            logger.debug(f"Calculated performance trends: {trends}")
            return trends

        except Exception as e:
            logger.error(f"Failed to calculate performance trends: {e}")
            return {"trends": "Error calculating trends"}

    def _calculate_trend_direction(
        self, values: List[float], reverse: bool = False
    ) -> str:
        """
        Calculate trend direction for a list of values.

        Args:
            values: List of numeric values
            reverse: Whether higher values indicate worse performance

        Returns:
            Trend direction string (improving, declining, stable)
        """
        if len(values) < 2:
            return "stable"

        try:
            # Calculate moving average
            window_size = min(7, len(values) // 2)
            if window_size < 1:
                window_size = 1

            # Calculate trend using linear regression approximation
            x_values = list(range(len(values)))
            y_values = values

            # Simple trend calculation
            first_half = values[: len(values) // 2]
            second_half = values[len(values) // 2 :]

            if not first_half or not second_half:
                return "stable"

            first_avg = statistics.mean(first_half)
            second_avg = statistics.mean(second_half)

            change_percentage = (
                ((second_avg - first_avg) / first_avg * 100) if first_avg > 0 else 0.0
            )

            # Determine trend direction
            if reverse:
                # For metrics where lower is better (e.g., response time)
                if change_percentage < -5.0:
                    return "improving"
                elif change_percentage > 5.0:
                    return "declining"
                else:
                    return "stable"
            else:
                # For metrics where higher is better (e.g., search score)
                if change_percentage > 5.0:
                    return "improving"
                elif change_percentage < -5.0:
                    return "declining"
                else:
                    return "stable"

        except Exception as e:
            logger.error(f"Failed to calculate trend direction: {e}")
            return "stable"

    def calculate_performance_score(self, metrics: PerformanceMetrics) -> float:
        """
        Calculate overall performance score.

        Args:
            metrics: PerformanceMetrics object

        Returns:
            Overall performance score between 0.0 and 1.0
        """
        try:
            # Weighted average of key metrics
            weights = {
                "search_score": 0.25,
                "response_time": 0.20,
                "cache_hit_rate": 0.15,
                "conversion_rate": 0.20,
                "price_coherence": 0.10,
                "diversity_score": 0.10,
            }

            # Normalize response time (lower is better)
            normalized_response_time = max(
                0.0, 1.0 - (metrics.avg_response_time / 5.0)
            )  # 5s as max

            score = (
                metrics.avg_search_score * weights["search_score"]
                + normalized_response_time * weights["response_time"]
                + metrics.cache_hit_rate * weights["cache_hit_rate"]
                + metrics.conversion_rate * weights["conversion_rate"]
                + metrics.avg_price_coherence * weights["price_coherence"]
                + metrics.avg_diversity_score * weights["diversity_score"]
            )

            logger.debug(f"Calculated performance score: {score:.3f}")
            return min(max(score, 0.0), 1.0)

        except Exception as e:
            logger.error(f"Failed to calculate performance score: {e}")
            return 0.0

    def get_performance_summary(self, metrics: PerformanceMetrics) -> Dict[str, Any]:
        """
        Get a summary of performance metrics.

        Args:
            metrics: PerformanceMetrics object

        Returns:
            Dictionary with performance summary
        """
        return {
            "avg_search_score": round(metrics.avg_search_score, 3),
            "avg_response_time": round(metrics.avg_response_time, 3),
            "cache_hit_rate": round(metrics.cache_hit_rate, 3),
            "conversion_rate": round(metrics.conversion_rate, 3),
            "price_filter_usage_rate": round(metrics.price_filter_usage_rate, 3),
            "fallback_usage_rate": round(metrics.fallback_usage_rate, 3),
            "avg_price_coherence": round(metrics.avg_price_coherence, 3),
            "avg_diversity_score": round(metrics.avg_diversity_score, 3),
            "avg_conversion_potential": round(metrics.avg_conversion_potential, 3),
            "overall_performance_score": round(
                self.calculate_performance_score(metrics), 3
            ),
        }

    def identify_performance_issues(
        self, metrics: PerformanceMetrics
    ) -> List[Dict[str, Any]]:
        """
        Identify potential performance issues.

        Args:
            metrics: PerformanceMetrics object

        Returns:
            List of identified issues
        """
        issues = []

        try:
            # Check search score
            if (
                metrics.avg_search_score
                < DEFAULT_PERFORMANCE_THRESHOLDS["search_score"]
            ):
                issues.append(
                    {
                        "type": "search_score",
                        "severity": (
                            "high" if metrics.avg_search_score < 0.4 else "medium"
                        ),
                        "message": f"Low average search score: {metrics.avg_search_score:.3f}",
                        "recommendation": "Consider improving search relevance and query understanding",
                    }
                )

            # Check response time
            if metrics.avg_response_time > 2.0:
                issues.append(
                    {
                        "type": "response_time",
                        "severity": (
                            "high" if metrics.avg_response_time > 5.0 else "medium"
                        ),
                        "message": f"High average response time: {metrics.avg_response_time:.3f}s",
                        "recommendation": "Consider optimizing search performance and caching",
                    }
                )

            # Check cache hit rate
            if metrics.cache_hit_rate < 0.3:
                issues.append(
                    {
                        "type": "cache_hit_rate",
                        "severity": "medium",
                        "message": f"Low cache hit rate: {metrics.cache_hit_rate:.3f}",
                        "recommendation": "Consider improving caching strategy",
                    }
                )

            # Check fallback usage
            if (
                metrics.fallback_usage_rate
                > DEFAULT_PERFORMANCE_THRESHOLDS["fallback_usage"]
            ):
                issues.append(
                    {
                        "type": "fallback_usage",
                        "severity": "medium",
                        "message": f"High fallback usage rate: {metrics.fallback_usage_rate:.3f}",
                        "recommendation": "Consider improving search accuracy and relevance",
                    }
                )

            # Check conversion rate
            if metrics.conversion_rate < 0.1:
                issues.append(
                    {
                        "type": "conversion_rate",
                        "severity": "high",
                        "message": f"Low conversion rate: {metrics.conversion_rate:.3f}",
                        "recommendation": "Consider improving search relevance and user experience",
                    }
                )

            logger.debug(f"Identified {len(issues)} performance issues")
            return issues

        except Exception as e:
            logger.error(f"Failed to identify performance issues: {e}")
            return []
