#!/usr/bin/env python3
"""
Benchmark History Manager Module

This module provides benchmark history management functionality.
It handles the storage, retrieval, and analysis of benchmark history.
"""

import json
import logging
import sqlite3
from datetime import datetime
from typing import Any, Dict, List, Optional

import pandas as pd

logger = logging.getLogger(__name__)

# Constants
DEFAULT_DB_PATH = "data/databases/findly_consolidated.db"


class BenchmarkHistoryManager:
    """
    Manager for benchmark history.

    Provides methods for storing, retrieving, and analyzing
    benchmark history data.
    """

    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        """
        Initialize the benchmark history manager.

        Args:
            db_path: Path to the database
        """
        self.db_path = db_path
        logger.info(f"Initialized BenchmarkHistoryManager with db_path: {db_path}")

    def save_benchmark_history(self, df: pd.DataFrame, store_id: str) -> bool:
        """
        Save benchmark history to database.

        Args:
            df: Benchmark results dataframe
            store_id: Store ID

        Returns:
            True if successful, False otherwise
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # Create benchmark_history table if it doesn't exist
                cursor.execute(
                    """
                    CREATE TABLE IF NOT EXISTS benchmark_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        store_id TEXT NOT NULL,
                        benchmark_date TEXT NOT NULL,
                        total_queries INTEGER,
                        avg_success_rate REAL,
                        avg_relevance_score REAL,
                        avg_response_time REAL,
                        price_filter_usage_rate REAL,
                        fallback_usage_rate REAL,
                        cache_hit_rate REAL,
                        successful_patterns TEXT,
                        problematic_patterns TEXT,
                        recommendations TEXT,
                        created_at TEXT NOT NULL
                    )
                """
                )

                # Calculate summary metrics
                summary_metrics = self._calculate_summary_metrics(df)

                # Convert lists to JSON strings
                successful_patterns_json = json.dumps(
                    summary_metrics.get("successful_patterns", [])
                )
                problematic_patterns_json = json.dumps(
                    summary_metrics.get("problematic_patterns", [])
                )
                recommendations_json = json.dumps(
                    summary_metrics.get("recommendations", [])
                )

                # Insert benchmark history
                cursor.execute(
                    """
                    INSERT INTO benchmark_history 
                    (store_id, benchmark_date, total_queries, avg_success_rate, 
                     avg_relevance_score, avg_response_time, price_filter_usage_rate,
                     fallback_usage_rate, cache_hit_rate, successful_patterns,
                     problematic_patterns, recommendations, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                    (
                        store_id,
                        datetime.now().strftime("%Y-%m-%d"),
                        summary_metrics.get("total_queries", 0),
                        summary_metrics.get("avg_success_rate", 0.0),
                        summary_metrics.get("avg_relevance_score", 0.0),
                        summary_metrics.get("avg_response_time", 0.0),
                        summary_metrics.get("price_filter_usage_rate", 0.0),
                        summary_metrics.get("fallback_usage_rate", 0.0),
                        summary_metrics.get("cache_hit_rate", 0.0),
                        successful_patterns_json,
                        problematic_patterns_json,
                        recommendations_json,
                        datetime.now().isoformat(),
                    ),
                )

                conn.commit()
                logger.info(f"Saved benchmark history for {store_id}")
                return True

        except Exception as e:
            logger.error(f"Error saving benchmark history for {store_id}: {e}")
            return False

    def _calculate_summary_metrics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Calculate summary metrics from benchmark results.

        Args:
            df: Benchmark results dataframe

        Returns:
            Dictionary of summary metrics
        """
        try:
            metrics = {
                "total_queries": len(df),
                "avg_success_rate": (
                    df["success_rate"].mean() if "success_rate" in df.columns else 0.0
                ),
                "avg_relevance_score": (
                    df["relevance_score"].mean()
                    if "relevance_score" in df.columns
                    else 0.0
                ),
                "avg_response_time": (
                    df["response_time"].mean() if "response_time" in df.columns else 0.0
                ),
                "price_filter_usage_rate": (
                    df["price_filter_used"].mean()
                    if "price_filter_used" in df.columns
                    else 0.0
                ),
                "fallback_usage_rate": (
                    df["fallback_used"].mean() if "fallback_used" in df.columns else 0.0
                ),
                "cache_hit_rate": (
                    df["cache_hit"].mean() if "cache_hit" in df.columns else 0.0
                ),
                "successful_patterns": [],
                "problematic_patterns": [],
                "recommendations": [],
            }

            # Extract successful patterns
            if "query_pattern" in df.columns and "success_rate" in df.columns:
                successful_df = df[df["success_rate"] >= 0.7]
                successful_patterns = successful_df["query_pattern"].unique()
                metrics["successful_patterns"] = list(successful_patterns)[:10]

            # Extract problematic patterns
            if "query_pattern" in df.columns and "success_rate" in df.columns:
                problematic_df = df[df["success_rate"] < 0.5]
                problematic_patterns = problematic_df["query_pattern"].unique()
                metrics["problematic_patterns"] = list(problematic_patterns)[:10]

            # Generate recommendations
            recommendations = []
            if metrics["avg_success_rate"] < 0.7:
                recommendations.append("Improve query success rate")
            if metrics["avg_response_time"] > 2.0:
                recommendations.append("Optimize response time")
            if metrics["avg_relevance_score"] < 0.6:
                recommendations.append("Enhance relevance scoring")

            if not recommendations:
                recommendations.append("Monitor performance metrics regularly")

            metrics["recommendations"] = recommendations

            return metrics

        except Exception as e:
            logger.error(f"Error calculating summary metrics: {e}")
            return {
                "total_queries": 0,
                "avg_success_rate": 0.0,
                "avg_relevance_score": 0.0,
                "avg_response_time": 0.0,
                "price_filter_usage_rate": 0.0,
                "fallback_usage_rate": 0.0,
                "cache_hit_rate": 0.0,
                "successful_patterns": [],
                "problematic_patterns": [],
                "recommendations": ["Monitor performance metrics regularly"],
            }

    def get_benchmark_history(
        self, store_id: str, limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get benchmark history for a store.

        Args:
            store_id: Store ID
            limit: Maximum number of history entries to return

        Returns:
            List of benchmark history entries
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute(
                    """
                    SELECT * FROM benchmark_history 
                    WHERE store_id = ? 
                    ORDER BY created_at DESC 
                    LIMIT ?
                """,
                    (store_id, limit),
                )

                history_entries = []
                for row in cursor.fetchall():
                    entry = self._row_to_history_entry(row)
                    if entry:
                        history_entries.append(entry)

                logger.info(
                    f"Retrieved {len(history_entries)} benchmark history entries for {store_id}"
                )
                return history_entries

        except Exception as e:
            logger.error(f"Error getting benchmark history for {store_id}: {e}")
            return []

    def _row_to_history_entry(self, row) -> Optional[Dict[str, Any]]:
        """
        Convert database row to history entry dictionary.

        Args:
            row: Database row

        Returns:
            History entry dictionary or None
        """
        try:
            return {
                "id": row[0],
                "store_id": row[1],
                "benchmark_date": row[2],
                "total_queries": row[3],
                "avg_success_rate": row[4],
                "avg_relevance_score": row[5],
                "avg_response_time": row[6],
                "price_filter_usage_rate": row[7],
                "fallback_usage_rate": row[8],
                "cache_hit_rate": row[9],
                "successful_patterns": json.loads(row[10]) if row[10] else [],
                "problematic_patterns": json.loads(row[11]) if row[11] else [],
                "recommendations": json.loads(row[12]) if row[12] else [],
                "created_at": row[13],
            }
        except Exception as e:
            logger.error(f"Error converting row to history entry: {e}")
            return None

    def get_benchmark_summary(self, store_id: str) -> Dict[str, Any]:
        """
        Get benchmark summary for a store.

        Args:
            store_id: Store ID

        Returns:
            Benchmark summary
        """
        try:
            history_entries = self.get_benchmark_history(store_id, limit=50)

            if not history_entries:
                return {
                    "store_id": store_id,
                    "total_benchmarks": 0,
                    "avg_success_rate": 0.0,
                    "avg_relevance_score": 0.0,
                    "avg_response_time": 0.0,
                    "trend": "stable",
                    "last_benchmark_date": None,
                    "recommendations": ["Run first benchmark"],
                }

            # Calculate summary metrics
            total_benchmarks = len(history_entries)
            avg_success_rate = (
                sum(e["avg_success_rate"] for e in history_entries) / total_benchmarks
            )
            avg_relevance_score = (
                sum(e["avg_relevance_score"] for e in history_entries)
                / total_benchmarks
            )
            avg_response_time = (
                sum(e["avg_response_time"] for e in history_entries) / total_benchmarks
            )

            # Calculate trend
            trend = self._calculate_trend(history_entries)

            # Get last benchmark date
            last_benchmark_date = (
                history_entries[0]["benchmark_date"] if history_entries else None
            )

            # Generate recommendations
            recommendations = self._generate_summary_recommendations(history_entries)

            return {
                "store_id": store_id,
                "total_benchmarks": total_benchmarks,
                "avg_success_rate": avg_success_rate,
                "avg_relevance_score": avg_relevance_score,
                "avg_response_time": avg_response_time,
                "trend": trend,
                "last_benchmark_date": last_benchmark_date,
                "recommendations": recommendations,
            }

        except Exception as e:
            logger.error(f"Error getting benchmark summary for {store_id}: {e}")
            return {
                "store_id": store_id,
                "total_benchmarks": 0,
                "avg_success_rate": 0.0,
                "avg_relevance_score": 0.0,
                "avg_response_time": 0.0,
                "trend": "unknown",
                "last_benchmark_date": None,
                "recommendations": ["Error retrieving benchmark summary"],
            }

    def _calculate_trend(self, history_entries: List[Dict[str, Any]]) -> str:
        """
        Calculate trend from benchmark history.

        Args:
            history_entries: List of history entries

        Returns:
            Trend string (improving, declining, stable)
        """
        try:
            if len(history_entries) < 2:
                return "stable"

            # Get recent entries (last 3)
            recent_entries = history_entries[:3]
            older_entries = (
                history_entries[3:6]
                if len(history_entries) >= 6
                else history_entries[3:]
            )

            if not older_entries:
                return "stable"

            # Calculate average success rates
            recent_avg = sum(e["avg_success_rate"] for e in recent_entries) / len(
                recent_entries
            )
            older_avg = sum(e["avg_success_rate"] for e in older_entries) / len(
                older_entries
            )

            # Determine trend
            if recent_avg > older_avg + 0.1:
                return "improving"
            elif recent_avg < older_avg - 0.1:
                return "declining"
            else:
                return "stable"

        except Exception as e:
            logger.error(f"Error calculating trend: {e}")
            return "stable"

    def _generate_summary_recommendations(
        self, history_entries: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Generate recommendations based on benchmark history.

        Args:
            history_entries: List of history entries

        Returns:
            List of recommendations
        """
        try:
            recommendations = []

            if not history_entries:
                return ["Run first benchmark"]

            # Analyze recent performance
            recent_entries = history_entries[:3]
            avg_success_rate = sum(e["avg_success_rate"] for e in recent_entries) / len(
                recent_entries
            )
            avg_response_time = sum(
                e["avg_response_time"] for e in recent_entries
            ) / len(recent_entries)

            if avg_success_rate < 0.7:
                recommendations.append("Focus on improving query success rates")

            if avg_response_time > 2.0:
                recommendations.append(
                    "Optimize response times through caching and indexing"
                )

            # Check for trends
            trend = self._calculate_trend(history_entries)
            if trend == "declining":
                recommendations.append("Investigate recent performance decline")
            elif trend == "improving":
                recommendations.append("Continue current optimization strategies")

            # Add general recommendations
            if len(recommendations) == 0:
                recommendations.append("Monitor performance metrics regularly")
                recommendations.append("Consider A/B testing for query patterns")

            return recommendations

        except Exception as e:
            logger.error(f"Error generating summary recommendations: {e}")
            return ["Monitor performance metrics regularly"]

    def delete_benchmark_history(
        self, store_id: str, before_date: Optional[str] = None
    ) -> bool:
        """
        Delete benchmark history for a store.

        Args:
            store_id: Store ID
            before_date: Delete entries before this date (optional)

        Returns:
            True if successful, False otherwise
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                if before_date:
                    cursor.execute(
                        """
                        DELETE FROM benchmark_history 
                        WHERE store_id = ? AND created_at < ?
                    """,
                        (store_id, before_date),
                    )
                else:
                    cursor.execute(
                        """
                        DELETE FROM benchmark_history 
                        WHERE store_id = ?
                    """,
                        (store_id,),
                    )

                deleted_count = cursor.rowcount
                conn.commit()

                logger.info(
                    f"Deleted {deleted_count} benchmark history entries for {store_id}"
                )
                return True

        except Exception as e:
            logger.error(f"Error deleting benchmark history for {store_id}: {e}")
            return False
