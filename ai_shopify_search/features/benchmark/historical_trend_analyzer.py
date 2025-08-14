#!/usr/bin/env python3
"""
Historical Trend Analyzer Module

This module provides historical trend analysis functionality for benchmark operations.
Extracted from enhanced_benchmark_search.py for better modularity.
"""

import json
import logging
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Constants
DEFAULT_DB_PATH = "../data/databases/search_knowledge_base.db"
DEFAULT_TREND_WINDOW_DAYS = 30
DEFAULT_CONFIDENCE_THRESHOLD = 0.7


@dataclass
class HistoricalTrend:
    """Historical performance trend for a store."""

    store_id: str
    metric_name: str
    baseline_value: float
    current_value: float
    trend_direction: str  # improving, declining, stable
    change_percentage: float
    confidence_level: float
    last_updated: datetime


class HistoricalTrendAnalyzer:
    """
    Analyzes historical trends for benchmark performance.

    Provides trend analysis and baseline comparison functionality.
    """

    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        """
        Initialize the historical trend analyzer.

        Args:
            db_path: Path to the knowledge base database
        """
        self.db_path = db_path
        logger.info(f"Initialized HistoricalTrendAnalyzer with database: {db_path}")

    def get_store_baseline(self, store_id: str) -> Optional[Dict[str, float]]:
        """
        Get baseline metrics for a store.

        Args:
            store_id: Store identifier

        Returns:
            Dictionary of baseline metrics or None if not found
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # Get the most recent baseline for the store
                query = """
                SELECT metric_name, metric_value, timestamp
                FROM store_baselines 
                WHERE store_id = ? 
                ORDER BY timestamp DESC 
                LIMIT 1
                """

                cursor.execute(query, (store_id,))
                result = cursor.fetchone()

                if result:
                    metric_name, metric_value, timestamp = result
                    logger.debug(
                        f"Found baseline for store {store_id}: {metric_name} = {metric_value}"
                    )
                    return {metric_name: float(metric_value)}
                else:
                    logger.debug(f"No baseline found for store {store_id}")
                    return None

        except Exception as e:
            logger.error(f"Error getting baseline for store {store_id}: {e}")
            return None

    def calculate_trends(
        self, current_metrics: Dict[str, float], baseline: Dict[str, float]
    ) -> Dict[str, HistoricalTrend]:
        """
        Calculate trends between current and baseline metrics.

        Args:
            current_metrics: Current metric values
            baseline: Baseline metric values

        Returns:
            Dictionary of HistoricalTrend objects
        """
        trends = {}

        for metric_name, current_value in current_metrics.items():
            if metric_name in baseline:
                baseline_value = baseline[metric_name]

                # Calculate change percentage
                if baseline_value != 0:
                    change_percentage = (
                        (current_value - baseline_value) / baseline_value
                    ) * 100
                else:
                    change_percentage = 0.0

                # Determine trend direction
                trend_direction = self._determine_trend_direction(change_percentage)

                # Calculate confidence level
                confidence_level = self._calculate_confidence_level(
                    current_value, baseline_value
                )

                trend = HistoricalTrend(
                    store_id="",  # Will be set by caller
                    metric_name=metric_name,
                    baseline_value=baseline_value,
                    current_value=current_value,
                    trend_direction=trend_direction,
                    change_percentage=round(change_percentage, 2),
                    confidence_level=round(confidence_level, 2),
                    last_updated=datetime.now(),
                )

                trends[metric_name] = trend

                logger.debug(
                    f"Calculated trend for {metric_name}: {trend_direction} "
                    f"({change_percentage:.2f}%), confidence {confidence_level:.2f}"
                )

        return trends

    def _determine_trend_direction(self, change_percentage: float) -> str:
        """
        Determine trend direction based on change percentage.

        Args:
            change_percentage: Percentage change from baseline

        Returns:
            Trend direction: improving, declining, or stable
        """
        if change_percentage > 5.0:
            return "improving"
        elif change_percentage < -5.0:
            return "declining"
        else:
            return "stable"

    def _calculate_confidence_level(
        self, current_value: float, baseline_value: float
    ) -> float:
        """
        Calculate confidence level for trend analysis.

        Args:
            current_value: Current metric value
            baseline_value: Baseline metric value

        Returns:
            Confidence level between 0.0 and 1.0
        """
        if baseline_value == 0:
            return 0.5  # Default confidence for zero baseline

        # Calculate relative change
        relative_change = abs(current_value - baseline_value) / baseline_value

        # Higher confidence for larger changes
        confidence = min(relative_change * 2.0, 1.0)

        # Boost confidence for significant changes
        if relative_change > 0.2:
            confidence = min(confidence + 0.2, 1.0)

        return confidence

    def get_historical_data(
        self,
        store_id: str,
        metric_name: str,
        days_back: int = DEFAULT_TREND_WINDOW_DAYS,
    ) -> List[Dict[str, Any]]:
        """
        Get historical data for a specific metric.

        Args:
            store_id: Store identifier
            metric_name: Name of the metric
            days_back: Number of days to look back

        Returns:
            List of historical data points
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # Get historical data for the specified period
                query = """
                SELECT metric_value, timestamp
                FROM store_metrics 
                WHERE store_id = ? AND metric_name = ? 
                AND timestamp >= datetime('now', '-{} days')
                ORDER BY timestamp ASC
                """.format(
                    days_back
                )

                cursor.execute(query, (store_id, metric_name))
                results = cursor.fetchall()

                historical_data = []
                for metric_value, timestamp in results:
                    historical_data.append(
                        {"metric_value": float(metric_value), "timestamp": timestamp}
                    )

                logger.debug(
                    f"Retrieved {len(historical_data)} historical data points "
                    f"for {store_id}:{metric_name}"
                )
                return historical_data

        except Exception as e:
            logger.error(
                f"Error getting historical data for {store_id}:{metric_name}: {e}"
            )
            return []

    def calculate_moving_average(
        self, historical_data: List[Dict[str, Any]], window_size: int = 7
    ) -> List[float]:
        """
        Calculate moving average for historical data.

        Args:
            historical_data: List of historical data points
            window_size: Size of the moving average window

        Returns:
            List of moving average values
        """
        if len(historical_data) < window_size:
            return []

        moving_averages = []
        for i in range(window_size - 1, len(historical_data)):
            window = historical_data[i - window_size + 1 : i + 1]
            avg_value = sum(point["metric_value"] for point in window) / window_size
            moving_averages.append(avg_value)

        return moving_averages

    def detect_anomalies(
        self, historical_data: List[Dict[str, Any]], threshold: float = 2.0
    ) -> List[Dict[str, Any]]:
        """
        Detect anomalies in historical data.

        Args:
            historical_data: List of historical data points
            threshold: Standard deviation threshold for anomaly detection

        Returns:
            List of detected anomalies
        """
        if len(historical_data) < 3:
            return []

        values = [point["metric_value"] for point in historical_data]
        mean_value = sum(values) / len(values)

        # Calculate standard deviation
        variance = sum((x - mean_value) ** 2 for x in values) / len(values)
        std_dev = variance**0.5

        anomalies = []
        for i, point in enumerate(historical_data):
            z_score = abs(point["metric_value"] - mean_value) / std_dev
            if z_score > threshold:
                anomalies.append(
                    {
                        "index": i,
                        "timestamp": point["timestamp"],
                        "value": point["metric_value"],
                        "z_score": z_score,
                        "deviation": point["metric_value"] - mean_value,
                    }
                )

        logger.debug(f"Detected {len(anomalies)} anomalies in historical data")
        return anomalies

    def get_trend_summary(self, trends: Dict[str, HistoricalTrend]) -> Dict[str, Any]:
        """
        Get a summary of all trends.

        Args:
            trends: Dictionary of HistoricalTrend objects

        Returns:
            Summary dictionary
        """
        if not trends:
            return {"total_trends": 0, "improving": 0, "declining": 0, "stable": 0}

        improving_count = sum(
            1 for trend in trends.values() if trend.trend_direction == "improving"
        )
        declining_count = sum(
            1 for trend in trends.values() if trend.trend_direction == "declining"
        )
        stable_count = sum(
            1 for trend in trends.values() if trend.trend_direction == "stable"
        )

        avg_confidence = sum(trend.confidence_level for trend in trends.values()) / len(
            trends
        )

        return {
            "total_trends": len(trends),
            "improving": improving_count,
            "declining": declining_count,
            "stable": stable_count,
            "avg_confidence": round(avg_confidence, 2),
            "most_improved": self._get_most_improved_metric(trends),
            "most_declined": self._get_most_declined_metric(trends),
        }

    def _get_most_improved_metric(
        self, trends: Dict[str, HistoricalTrend]
    ) -> Optional[str]:
        """Get the metric with the most improvement."""
        improving_trends = [
            t for t in trends.values() if t.trend_direction == "improving"
        ]
        if improving_trends:
            return max(improving_trends, key=lambda t: t.change_percentage).metric_name
        return None

    def _get_most_declined_metric(
        self, trends: Dict[str, HistoricalTrend]
    ) -> Optional[str]:
        """Get the metric with the most decline."""
        declining_trends = [
            t for t in trends.values() if t.trend_direction == "declining"
        ]
        if declining_trends:
            return min(declining_trends, key=lambda t: t.change_percentage).metric_name
        return None
