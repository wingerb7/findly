#!/usr/bin/env python3
"""
Transfer Applicator Module

This module provides transfer application functionality.
It handles the application of transfer recommendations to target stores.
"""

import json
import logging
import sqlite3
from datetime import datetime
from typing import Any, Dict, List, Optional

from .recommendation_generator import TransferRecommendation

logger = logging.getLogger(__name__)

# Constants
DEFAULT_DB_PATH = "data/databases/findly_consolidated.db"

# Error Messages
ERROR_STORING_TRANSFER = "Error storing transfer application: {error}"
ERROR_APPLYING_RECOMMENDATION = "Error applying recommendation: {error}"


class TransferApplicator:
    """
    Applicator for transfer recommendations.

    Provides methods for applying transfer recommendations
    to target stores and tracking their results.
    """

    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        """
        Initialize the transfer applicator.

        Args:
            db_path: Path to the database
        """
        self.db_path = db_path
        logger.info(f"Initialized TransferApplicator with db_path: {db_path}")

    def apply_transfer_recommendations(
        self, target_store_id: str, recommendations: List[TransferRecommendation]
    ) -> Dict[str, Any]:
        """
        Apply transfer recommendations to a target store.

        Args:
            target_store_id: Target store ID
            recommendations: List of transfer recommendations

        Returns:
            Dictionary with application results
        """
        try:
            results = {
                "target_store_id": target_store_id,
                "applied_recommendations": [],
                "failed_recommendations": [],
                "total_applied": 0,
                "total_failed": 0,
                "application_timestamp": datetime.now().isoformat(),
            }

            for recommendation in recommendations:
                try:
                    application_result = self._apply_recommendation(
                        target_store_id, recommendation
                    )
                    results["applied_recommendations"].append(application_result)
                    results["total_applied"] += 1

                    # Store the application
                    self._store_transfer_application(
                        target_store_id, recommendation, application_result
                    )

                except Exception as e:
                    logger.error(
                        f"Failed to apply recommendation {recommendation.pattern_type}: {e}"
                    )
                    results["failed_recommendations"].append(
                        {
                            "pattern_type": recommendation.pattern_type,
                            "error": str(e),
                            "timestamp": datetime.now().isoformat(),
                        }
                    )
                    results["total_failed"] += 1

            logger.info(
                f"Applied {results['total_applied']} recommendations to store {target_store_id}"
            )
            return results

        except Exception as e:
            logger.error(
                f"Error applying transfer recommendations to store {target_store_id}: {e}"
            )
            return {
                "target_store_id": target_store_id,
                "error": str(e),
                "applied_recommendations": [],
                "failed_recommendations": [],
                "total_applied": 0,
                "total_failed": len(recommendations),
                "application_timestamp": datetime.now().isoformat(),
            }

    def _apply_recommendation(
        self, target_store_id: str, recommendation: TransferRecommendation
    ) -> Dict[str, Any]:
        """
        Apply a single recommendation to a target store.

        Args:
            target_store_id: Target store ID
            recommendation: Transfer recommendation

        Returns:
            Application result
        """
        try:
            result = {
                "pattern_type": recommendation.pattern_type,
                "pattern_description": recommendation.pattern_description,
                "source_stores": recommendation.source_stores,
                "expected_improvement": recommendation.expected_improvement,
                "confidence": recommendation.confidence,
                "risk_level": recommendation.risk_level,
                "implementation_steps": recommendation.implementation_steps,
                "application_status": "applied",
                "application_timestamp": datetime.now().isoformat(),
                "estimated_completion_time": self._estimate_completion_time(
                    recommendation
                ),
                "implementation_notes": self._generate_implementation_notes(
                    recommendation
                ),
            }

            # Apply the recommendation based on pattern type
            if recommendation.pattern_type == "top_categories":
                result.update(
                    self._apply_category_recommendation(target_store_id, recommendation)
                )
            elif recommendation.pattern_type == "price_range":
                result.update(
                    self._apply_price_recommendation(target_store_id, recommendation)
                )
            elif recommendation.pattern_type == "search_performance":
                result.update(
                    self._apply_performance_recommendation(
                        target_store_id, recommendation
                    )
                )
            else:
                result.update(
                    self._apply_generic_recommendation(target_store_id, recommendation)
                )

            return result

        except Exception as e:
            logger.error(
                f"Error applying recommendation {recommendation.pattern_type}: {e}"
            )
            raise Exception(ERROR_APPLYING_RECOMMENDATION.format(error=str(e)))

    def _apply_category_recommendation(
        self, target_store_id: str, recommendation: TransferRecommendation
    ) -> Dict[str, Any]:
        """
        Apply category-related recommendation.

        Args:
            target_store_id: Target store ID
            recommendation: Transfer recommendation

        Returns:
            Application details
        """
        try:
            # Extract category information from recommendation
            category_data = (
                recommendation.pattern_data
                if hasattr(recommendation, "pattern_data")
                else {}
            )

            return {
                "applied_changes": {
                    "category_optimization": True,
                    "top_categories": category_data.get("categories", []),
                    "category_diversity_score": category_data.get(
                        "diversity_score", 0.0
                    ),
                },
                "implementation_priority": (
                    "high" if recommendation.expected_improvement > 0.7 else "medium"
                ),
                "monitoring_metrics": [
                    "category_performance",
                    "conversion_rate",
                    "revenue",
                ],
            }

        except Exception as e:
            logger.error(f"Error applying category recommendation: {e}")
            return {
                "applied_changes": {},
                "implementation_priority": "low",
                "monitoring_metrics": [],
            }

    def _apply_price_recommendation(
        self, target_store_id: str, recommendation: TransferRecommendation
    ) -> Dict[str, Any]:
        """
        Apply price-related recommendation.

        Args:
            target_store_id: Target store ID
            recommendation: Transfer recommendation

        Returns:
            Application details
        """
        try:
            # Extract price information from recommendation
            price_data = (
                recommendation.pattern_data
                if hasattr(recommendation, "pattern_data")
                else {}
            )

            return {
                "applied_changes": {
                    "price_optimization": True,
                    "price_range": {
                        "min_price": price_data.get("min_price", 0),
                        "max_price": price_data.get("max_price", 0),
                        "avg_price": price_data.get("avg_price", 0),
                    },
                    "price_positioning": price_data.get("price_position", "mid-range"),
                },
                "implementation_priority": (
                    "high" if recommendation.expected_improvement > 0.7 else "medium"
                ),
                "monitoring_metrics": [
                    "conversion_rate",
                    "average_order_value",
                    "revenue",
                ],
            }

        except Exception as e:
            logger.error(f"Error applying price recommendation: {e}")
            return {
                "applied_changes": {},
                "implementation_priority": "low",
                "monitoring_metrics": [],
            }

    def _apply_performance_recommendation(
        self, target_store_id: str, recommendation: TransferRecommendation
    ) -> Dict[str, Any]:
        """
        Apply performance-related recommendation.

        Args:
            target_store_id: Target store ID
            recommendation: Transfer recommendation

        Returns:
            Application details
        """
        try:
            # Extract performance information from recommendation
            performance_data = (
                recommendation.pattern_data
                if hasattr(recommendation, "pattern_data")
                else {}
            )

            return {
                "applied_changes": {
                    "performance_optimization": True,
                    "search_performance": {
                        "target_search_time": performance_data.get(
                            "avg_search_time", 1.0
                        ),
                        "performance_level": performance_data.get(
                            "performance_level", "medium"
                        ),
                    },
                    "conversion_optimization": {
                        "target_conversion_rate": performance_data.get(
                            "conversion_rate", 0.02
                        ),
                        "conversion_level": performance_data.get(
                            "conversion_level", "medium"
                        ),
                    },
                },
                "implementation_priority": (
                    "high" if recommendation.expected_improvement > 0.7 else "medium"
                ),
                "monitoring_metrics": [
                    "search_time",
                    "conversion_rate",
                    "user_satisfaction",
                ],
            }

        except Exception as e:
            logger.error(f"Error applying performance recommendation: {e}")
            return {
                "applied_changes": {},
                "implementation_priority": "low",
                "monitoring_metrics": [],
            }

    def _apply_generic_recommendation(
        self, target_store_id: str, recommendation: TransferRecommendation
    ) -> Dict[str, Any]:
        """
        Apply generic recommendation.

        Args:
            target_store_id: Target store ID
            recommendation: Transfer recommendation

        Returns:
            Application details
        """
        try:
            return {
                "applied_changes": {
                    "pattern_implementation": True,
                    "pattern_type": recommendation.pattern_type,
                    "pattern_description": recommendation.pattern_description,
                },
                "implementation_priority": "medium",
                "monitoring_metrics": ["general_performance", "user_satisfaction"],
            }

        except Exception as e:
            logger.error(f"Error applying generic recommendation: {e}")
            return {
                "applied_changes": {},
                "implementation_priority": "low",
                "monitoring_metrics": [],
            }

    def _estimate_completion_time(self, recommendation: TransferRecommendation) -> str:
        """
        Estimate completion time for a recommendation.

        Args:
            recommendation: Transfer recommendation

        Returns:
            Estimated completion time
        """
        try:
            # Estimate based on pattern type and complexity
            base_times = {
                "top_categories": "2-4 weeks",
                "category_diversity": "1-2 weeks",
                "price_range": "1-3 weeks",
                "price_positioning": "2-4 weeks",
                "search_performance": "3-6 weeks",
                "conversion_pattern": "4-8 weeks",
                "popular_queries": "1-2 weeks",
                "query_complexity": "2-3 weeks",
                "seasonal_behavior": "1-3 months",
                "user_behavior": "2-4 weeks",
            }

            return base_times.get(recommendation.pattern_type, "2-4 weeks")

        except Exception as e:
            logger.error(f"Error estimating completion time: {e}")
            return "2-4 weeks"

    def _generate_implementation_notes(
        self, recommendation: TransferRecommendation
    ) -> List[str]:
        """
        Generate implementation notes for a recommendation.

        Args:
            recommendation: Transfer recommendation

        Returns:
            List of implementation notes
        """
        try:
            notes = [
                f"Implement {recommendation.pattern_type} patterns from {len(recommendation.source_stores)} similar stores",
                f"Expected improvement: {recommendation.expected_improvement:.1%}",
                f"Confidence level: {recommendation.confidence:.1%}",
                f"Risk level: {recommendation.risk_level}",
                "Monitor performance closely during implementation",
                "Adjust strategy based on initial results",
            ]

            return notes

        except Exception as e:
            logger.error(f"Error generating implementation notes: {e}")
            return ["Implement pattern and monitor results"]

    def _store_transfer_application(
        self,
        target_store_id: str,
        recommendation: TransferRecommendation,
        result: Dict[str, Any],
    ):
        """
        Store transfer application in database.

        Args:
            target_store_id: Target store ID
            recommendation: Transfer recommendation
            result: Application result
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    """
                    INSERT INTO transfer_applications (
                        target_store_id, pattern_type, pattern_description,
                        source_stores, expected_improvement, confidence,
                        risk_level, application_status, application_result,
                        applied_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                    (
                        target_store_id,
                        recommendation.pattern_type,
                        recommendation.pattern_description,
                        json.dumps(recommendation.source_stores),
                        recommendation.expected_improvement,
                        recommendation.confidence,
                        recommendation.risk_level,
                        result.get("application_status", "applied"),
                        json.dumps(result),
                        datetime.now().isoformat(),
                    ),
                )
                conn.commit()

        except Exception as e:
            logger.error(ERROR_STORING_TRANSFER.format(error=str(e)))

    def get_transfer_history(self, store_id: str) -> List[Dict[str, Any]]:
        """
        Get transfer history for a store.

        Args:
            store_id: Store ID

        Returns:
            List of transfer applications
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute(
                    """
                    SELECT * FROM transfer_applications 
                    WHERE target_store_id = ? 
                    ORDER BY applied_at DESC
                """,
                    (store_id,),
                )

                history = []
                for row in cursor.fetchall():
                    history.append(
                        {
                            "pattern_type": row[1],
                            "pattern_description": row[2],
                            "source_stores": json.loads(row[3]),
                            "expected_improvement": row[4],
                            "confidence": row[5],
                            "risk_level": row[6],
                            "application_status": row[7],
                            "application_result": json.loads(row[8]),
                            "applied_at": row[9],
                        }
                    )

                return history

        except Exception as e:
            logger.error(f"Error getting transfer history: {e}")
            return []
