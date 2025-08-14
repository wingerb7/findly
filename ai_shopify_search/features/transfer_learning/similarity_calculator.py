#!/usr/bin/env python3
"""
Similarity Calculator Module

This module provides similarity calculation functionality for transfer learning.
It handles various types of similarity calculations between stores.
"""

import logging
import statistics
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

# Constants
DEFAULT_SIMILARITY_WEIGHTS = {
    "category_distribution": 0.3,
    "price_range": 0.25,
    "product_count": 0.15,
    "performance_metrics": 0.2,
    "query_patterns": 0.1,
}

SIMILARITY_THRESHOLDS = {
    "high_similarity": 0.8,
    "medium_similarity": 0.6,
    "low_similarity": 0.4,
    "minimum_similarity": 0.2,
}


@dataclass
class StoreSimilarity:
    """Represents similarity between two stores."""

    store_id_1: str
    store_id_2: str
    similarity_score: float
    similarity_factors: Dict[str, float]
    confidence: float


class SimilarityCalculator:
    """
    Calculator for various types of similarities between stores.

    Provides methods for calculating different types of similarities
    and aggregating them into overall similarity scores.
    """

    def __init__(self, similarity_weights: Optional[Dict[str, float]] = None):
        """
        Initialize the similarity calculator.

        Args:
            similarity_weights: Weights for different similarity factors
        """
        self.similarity_weights = (
            similarity_weights or DEFAULT_SIMILARITY_WEIGHTS.copy()
        )
        logger.info("Initialized SimilarityCalculator")

    def calculate_store_similarity(self, store1: Any, store2: Any) -> StoreSimilarity:
        """
        Calculate overall similarity between two stores.

        Args:
            store1: First store profile
            store2: Second store profile

        Returns:
            StoreSimilarity object
        """
        try:
            similarity_factors = {}

            # Calculate individual similarity factors
            similarity_factors["category_distribution"] = (
                self._calculate_distribution_similarity(
                    store1.get("category_distribution", {}),
                    store2.get("category_distribution", {}),
                )
            )

            similarity_factors["price_range"] = self._calculate_price_range_similarity(
                (store1.get("min_price", 0), store1.get("max_price", 0)),
                (store2.get("min_price", 0), store2.get("max_price", 0)),
            )

            similarity_factors["product_count"] = self._calculate_numeric_similarity(
                store1.get("product_count", 0), store2.get("product_count", 0)
            )

            similarity_factors["performance_metrics"] = (
                self._calculate_performance_similarity(store1, store2)
            )
            similarity_factors["query_patterns"] = self._calculate_pattern_similarity(
                store1, store2
            )

            # Calculate weighted similarity score
            similarity_score = self._calculate_weighted_similarity_score(
                similarity_factors
            )

            # Calculate confidence
            confidence = self._calculate_similarity_confidence(similarity_factors)

            return StoreSimilarity(
                store_id_1=store1.get("store_id", ""),
                store_id_2=store2.get("store_id", ""),
                similarity_score=similarity_score,
                similarity_factors=similarity_factors,
                confidence=confidence,
            )

        except Exception as e:
            logger.error(f"Error calculating store similarity: {e}")
            return StoreSimilarity(
                store_id_1=store1.get("store_id", ""),
                store_id_2=store2.get("store_id", ""),
                similarity_score=0.0,
                similarity_factors={},
                confidence=0.0,
            )

    def _calculate_distribution_similarity(
        self, dist1: Dict[str, int], dist2: Dict[str, int]
    ) -> float:
        """
        Calculate similarity between two distributions.

        Args:
            dist1: First distribution
            dist2: Second distribution

        Returns:
            Similarity score between 0.0 and 1.0
        """
        try:
            if not dist1 or not dist2:
                return 0.0

            # Get all unique keys
            all_keys = set(dist1.keys()) | set(dist2.keys())
            if not all_keys:
                return 0.0

            # Calculate normalized distributions
            total1 = sum(dist1.values()) or 1
            total2 = sum(dist2.values()) or 1

            normalized1 = {k: dist1.get(k, 0) / total1 for k in all_keys}
            normalized2 = {k: dist2.get(k, 0) / total2 for k in all_keys}

            # Calculate cosine similarity
            dot_product = sum(normalized1[k] * normalized2[k] for k in all_keys)
            magnitude1 = sum(v**2 for v in normalized1.values()) ** 0.5
            magnitude2 = sum(v**2 for v in normalized2.values()) ** 0.5

            if magnitude1 == 0 or magnitude2 == 0:
                return 0.0

            similarity = dot_product / (magnitude1 * magnitude2)
            return max(0.0, min(1.0, similarity))

        except Exception as e:
            logger.error(f"Error calculating distribution similarity: {e}")
            return 0.0

    def _calculate_price_range_similarity(
        self, range1: Tuple[float, float], range2: Tuple[float, float]
    ) -> float:
        """
        Calculate similarity between two price ranges.

        Args:
            range1: First price range (min, max)
            range2: Second price range (min, max)

        Returns:
            Similarity score between 0.0 and 1.0
        """
        try:
            min1, max1 = range1
            min2, max2 = range2

            if max1 == 0 or max2 == 0:
                return 0.0

            # Calculate overlap
            overlap_min = max(min1, min2)
            overlap_max = min(max1, max2)

            if overlap_max < overlap_min:
                return 0.0

            overlap_size = overlap_max - overlap_min
            total_size = max(max1 - min1, max2 - min2)

            if total_size == 0:
                return 1.0 if min1 == min2 and max1 == max2 else 0.0

            similarity = overlap_size / total_size
            return max(0.0, min(1.0, similarity))

        except Exception as e:
            logger.error(f"Error calculating price range similarity: {e}")
            return 0.0

    def _calculate_numeric_similarity(self, val1: float, val2: float) -> float:
        """
        Calculate similarity between two numeric values.

        Args:
            val1: First value
            val2: Second value

        Returns:
            Similarity score between 0.0 and 1.0
        """
        try:
            if val1 == 0 and val2 == 0:
                return 1.0

            if val1 == 0 or val2 == 0:
                return 0.0

            # Calculate relative difference
            max_val = max(abs(val1), abs(val2))
            diff = abs(val1 - val2)

            similarity = 1.0 - (diff / max_val)
            return max(0.0, min(1.0, similarity))

        except Exception as e:
            logger.error(f"Error calculating numeric similarity: {e}")
            return 0.0

    def _calculate_performance_similarity(self, store1: Any, store2: Any) -> float:
        """
        Calculate similarity between performance metrics.

        Args:
            store1: First store profile
            store2: Second store profile

        Returns:
            Similarity score between 0.0 and 1.0
        """
        try:
            # Extract performance metrics
            metrics1 = store1.get("performance_metrics", {})
            metrics2 = store2.get("performance_metrics", {})

            if not metrics1 or not metrics2:
                return 0.0

            # Calculate similarity for each metric
            similarities = []

            for metric in ["avg_search_time", "conversion_rate", "bounce_rate"]:
                val1 = metrics1.get(metric, 0)
                val2 = metrics2.get(metric, 0)
                similarities.append(self._calculate_numeric_similarity(val1, val2))

            return statistics.mean(similarities) if similarities else 0.0

        except Exception as e:
            logger.error(f"Error calculating performance similarity: {e}")
            return 0.0

    def _calculate_pattern_similarity(self, store1: Any, store2: Any) -> float:
        """
        Calculate similarity between query patterns.

        Args:
            store1: First store profile
            store2: Second store profile

        Returns:
            Similarity score between 0.0 and 1.0
        """
        try:
            patterns1 = store1.get("query_patterns", {})
            patterns2 = store2.get("query_patterns", {})

            if not patterns1 or not patterns2:
                return 0.0

            # Calculate similarity between pattern distributions
            return self._calculate_distribution_similarity(patterns1, patterns2)

        except Exception as e:
            logger.error(f"Error calculating pattern similarity: {e}")
            return 0.0

    def _calculate_weighted_similarity_score(
        self, similarity_factors: Dict[str, float]
    ) -> float:
        """
        Calculate weighted similarity score from individual factors.

        Args:
            similarity_factors: Dictionary of similarity factors

        Returns:
            Weighted similarity score between 0.0 and 1.0
        """
        try:
            if not similarity_factors:
                return 0.0

            weighted_sum = 0.0
            total_weight = 0.0

            for factor, score in similarity_factors.items():
                weight = self.similarity_weights.get(factor, 0.0)
                weighted_sum += score * weight
                total_weight += weight

            if total_weight == 0:
                return 0.0

            return weighted_sum / total_weight

        except Exception as e:
            logger.error(f"Error calculating weighted similarity score: {e}")
            return 0.0

    def _calculate_similarity_confidence(
        self, similarity_factors: Dict[str, float]
    ) -> float:
        """
        Calculate confidence in similarity calculation.

        Args:
            similarity_factors: Dictionary of similarity factors

        Returns:
            Confidence score between 0.0 and 1.0
        """
        try:
            if not similarity_factors:
                return 0.0

            # Calculate confidence based on number of factors and their quality
            valid_factors = sum(1 for score in similarity_factors.values() if score > 0)
            total_factors = len(similarity_factors)

            if total_factors == 0:
                return 0.0

            factor_confidence = valid_factors / total_factors

            # Calculate average quality of factors
            avg_quality = (
                statistics.mean(similarity_factors.values())
                if similarity_factors
                else 0.0
            )

            # Combine factor confidence and quality
            confidence = (factor_confidence + avg_quality) / 2
            return max(0.0, min(1.0, confidence))

        except Exception as e:
            logger.error(f"Error calculating similarity confidence: {e}")
            return 0.0
