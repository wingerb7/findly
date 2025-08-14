#!/usr/bin/env python3
"""
Store Similarity Module

This module provides store similarity calculation functionality.
Extracted from store_profile.py for better modularity.
"""

import logging
import statistics
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

# Constants
DEFAULT_SIMILARITY_LIMIT = 5
SIMILARITY_WEIGHTS = {
    "category": 0.3,
    "price": 0.25,
    "performance": 0.25,
    "search": 0.2,
}


@dataclass
class StoreSimilarity:
    """Represents similarity between two stores."""

    store_id_1: str
    store_id_2: str
    overall_similarity: float
    category_similarity: float
    price_similarity: float
    performance_similarity: float
    search_similarity: float
    confidence: float
    comparison_date: datetime


class StoreSimilarityCalculator:
    """
    Calculator for store similarity.

    Provides comprehensive analysis of store similarities and comparisons.
    """

    def __init__(self):
        """Initialize the store similarity calculator."""
        logger.info("Initialized StoreSimilarityCalculator")

    def calculate_store_similarity(
        self, store1_profile: Any, store2_profile: Any
    ) -> StoreSimilarity:
        """
        Calculate similarity between two stores.

        Args:
            store1_profile: First store profile
            store2_profile: Second store profile

        Returns:
            StoreSimilarity object with calculated similarities
        """
        try:
            # Calculate individual similarities
            category_similarity = self._calculate_category_similarity(
                store1_profile.characteristics.category_distribution,
                store2_profile.characteristics.category_distribution,
            )

            price_similarity = self._calculate_price_similarity(
                store1_profile.characteristics.price_range,
                store2_profile.characteristics.price_range,
            )

            performance_similarity = self._calculate_performance_similarity(
                store1_profile.performance_metrics, store2_profile.performance_metrics
            )

            search_similarity = self._calculate_search_similarity(
                store1_profile.search_characteristics,
                store2_profile.search_characteristics,
            )

            # Calculate overall similarity using weighted average
            overall_similarity = (
                category_similarity * SIMILARITY_WEIGHTS["category"]
                + price_similarity * SIMILARITY_WEIGHTS["price"]
                + performance_similarity * SIMILARITY_WEIGHTS["performance"]
                + search_similarity * SIMILARITY_WEIGHTS["search"]
            )

            # Calculate confidence based on data quality
            confidence = self._calculate_similarity_confidence(
                store1_profile, store2_profile
            )

            similarity = StoreSimilarity(
                store_id_1=store1_profile.store_id,
                store_id_2=store2_profile.store_id,
                overall_similarity=overall_similarity,
                category_similarity=category_similarity,
                price_similarity=price_similarity,
                performance_similarity=performance_similarity,
                search_similarity=search_similarity,
                confidence=confidence,
                comparison_date=datetime.now(),
            )

            logger.debug(
                f"Calculated similarity between {store1_profile.store_id} and {store2_profile.store_id}: "
                f"overall={overall_similarity:.3f}, category={category_similarity:.3f}, "
                f"price={price_similarity:.3f}, performance={performance_similarity:.3f}"
            )

            return similarity

        except Exception as e:
            logger.error(f"Failed to calculate store similarity: {e}")
            return self._create_empty_similarity(
                store1_profile.store_id, store2_profile.store_id
            )

    def _calculate_category_similarity(
        self, dist1: Dict[str, int], dist2: Dict[str, int]
    ) -> float:
        """
        Calculate category similarity between two stores.

        Args:
            dist1: Category distribution of first store
            dist2: Category distribution of second store

        Returns:
            Category similarity score between 0.0 and 1.0
        """
        try:
            if not dist1 or not dist2:
                return 0.0

            # Get all unique categories
            all_categories = set(dist1.keys()) | set(dist2.keys())
            if not all_categories:
                return 0.0

            # Calculate normalized distributions
            total1 = sum(dist1.values()) if dist1.values() else 1
            total2 = sum(dist2.values()) if dist2.values() else 1

            normalized1 = {cat: count / total1 for cat, count in dist1.items()}
            normalized2 = {cat: count / total2 for cat, count in dist2.items()}

            # Calculate cosine similarity
            numerator = 0.0
            sum1_sq = 0.0
            sum2_sq = 0.0

            for category in all_categories:
                val1 = normalized1.get(category, 0.0)
                val2 = normalized2.get(category, 0.0)

                numerator += val1 * val2
                sum1_sq += val1 * val1
                sum2_sq += val2 * val2

            denominator = (sum1_sq**0.5) * (sum2_sq**0.5)

            if denominator == 0.0:
                return 0.0

            similarity = numerator / denominator
            return min(max(similarity, 0.0), 1.0)

        except Exception as e:
            logger.error(f"Failed to calculate category similarity: {e}")
            return 0.0

    def _calculate_price_similarity(
        self, range1: Tuple[float, float], range2: Tuple[float, float]
    ) -> float:
        """
        Calculate price similarity between two stores.

        Args:
            range1: Price range of first store (min, max)
            range2: Price range of second store (min, max)

        Returns:
            Price similarity score between 0.0 and 1.0
        """
        try:
            if not range1 or not range2:
                return 0.0

            min1, max1 = range1
            min2, max2 = range2

            # Calculate overlap
            overlap_min = max(min1, min2)
            overlap_max = min(max1, max2)

            if overlap_max < overlap_min:
                return 0.0

            overlap_size = overlap_max - overlap_min
            total_size = max(max1, max2) - min(min1, min2)

            if total_size == 0.0:
                return 1.0 if min1 == min2 and max1 == max2 else 0.0

            # Calculate similarity based on overlap
            overlap_ratio = overlap_size / total_size

            # Also consider the difference in average prices
            avg1 = (min1 + max1) / 2
            avg2 = (min2 + max2) / 2

            if avg1 == 0.0 and avg2 == 0.0:
                price_diff_ratio = 1.0
            elif avg1 == 0.0 or avg2 == 0.0:
                price_diff_ratio = 0.0
            else:
                price_diff = abs(avg1 - avg2)
                max_avg = max(avg1, avg2)
                price_diff_ratio = max(0.0, 1.0 - (price_diff / max_avg))

            # Combine overlap and price difference
            similarity = (overlap_ratio * 0.7) + (price_diff_ratio * 0.3)
            return min(max(similarity, 0.0), 1.0)

        except Exception as e:
            logger.error(f"Failed to calculate price similarity: {e}")
            return 0.0

    def _calculate_performance_similarity(self, metrics1: Any, metrics2: Any) -> float:
        """
        Calculate performance similarity between two stores.

        Args:
            metrics1: Performance metrics of first store
            metrics2: Performance metrics of second store

        Returns:
            Performance similarity score between 0.0 and 1.0
        """
        try:
            if not metrics1 or not metrics2:
                return 0.0

            # Calculate similarity for each metric
            similarities = []

            # Search score similarity
            if hasattr(metrics1, "avg_search_score") and hasattr(
                metrics2, "avg_search_score"
            ):
                score_diff = abs(metrics1.avg_search_score - metrics2.avg_search_score)
                score_similarity = max(0.0, 1.0 - score_diff)
                similarities.append(score_similarity)

            # Response time similarity
            if hasattr(metrics1, "avg_response_time") and hasattr(
                metrics2, "avg_response_time"
            ):
                time_diff = abs(metrics1.avg_response_time - metrics2.avg_response_time)
                time_similarity = max(
                    0.0, 1.0 - (time_diff / 5.0)
                )  # 5s as max difference
                similarities.append(time_similarity)

            # Cache hit rate similarity
            if hasattr(metrics1, "cache_hit_rate") and hasattr(
                metrics2, "cache_hit_rate"
            ):
                cache_diff = abs(metrics1.cache_hit_rate - metrics2.cache_hit_rate)
                cache_similarity = max(0.0, 1.0 - cache_diff)
                similarities.append(cache_similarity)

            # Conversion rate similarity
            if hasattr(metrics1, "conversion_rate") and hasattr(
                metrics2, "conversion_rate"
            ):
                conv_diff = abs(metrics1.conversion_rate - metrics2.conversion_rate)
                conv_similarity = max(0.0, 1.0 - conv_diff)
                similarities.append(conv_similarity)

            # Calculate average similarity
            if similarities:
                return statistics.mean(similarities)
            else:
                return 0.0

        except Exception as e:
            logger.error(f"Failed to calculate performance similarity: {e}")
            return 0.0

    def _calculate_search_similarity(self, search1: Any, search2: Any) -> float:
        """
        Calculate search similarity between two stores.

        Args:
            search1: Search characteristics of first store
            search2: Search characteristics of second store

        Returns:
            Search similarity score between 0.0 and 1.0
        """
        try:
            if not search1 or not search2:
                return 0.0

            similarities = []

            # Category similarity
            if hasattr(search1, "most_searched_categories") and hasattr(
                search2, "most_searched_categories"
            ):
                cat_similarity = self._calculate_list_similarity(
                    search1.most_searched_categories, search2.most_searched_categories
                )
                similarities.append(cat_similarity)

            # Query patterns similarity
            if hasattr(search1, "common_query_patterns") and hasattr(
                search2, "common_query_patterns"
            ):
                pattern_similarity = self._calculate_list_similarity(
                    search1.common_query_patterns, search2.common_query_patterns
                )
                similarities.append(pattern_similarity)

            # Price sensitivity similarity
            if hasattr(search1, "price_sensitivity") and hasattr(
                search2, "price_sensitivity"
            ):
                sensitivity_similarity = (
                    1.0
                    if search1.price_sensitivity == search2.price_sensitivity
                    else 0.5
                )
                similarities.append(sensitivity_similarity)

            # Brand similarity
            if hasattr(search1, "popular_brands") and hasattr(
                search2, "popular_brands"
            ):
                brand_similarity = self._calculate_list_similarity(
                    search1.popular_brands, search2.popular_brands
                )
                similarities.append(brand_similarity)

            # Calculate average similarity
            if similarities:
                return statistics.mean(similarities)
            else:
                return 0.0

        except Exception as e:
            logger.error(f"Failed to calculate search similarity: {e}")
            return 0.0

    def _calculate_list_similarity(self, list1: List[str], list2: List[str]) -> float:
        """
        Calculate similarity between two lists of strings.

        Args:
            list1: First list
            list2: Second list

        Returns:
            Similarity score between 0.0 and 1.0
        """
        try:
            if not list1 or not list2:
                return 0.0

            # Convert to sets for intersection calculation
            set1 = set(list1)
            set2 = set(list2)

            if not set1 and not set2:
                return 1.0
            elif not set1 or not set2:
                return 0.0

            # Calculate Jaccard similarity
            intersection = len(set1.intersection(set2))
            union = len(set1.union(set2))

            if union == 0:
                return 0.0

            return intersection / union

        except Exception as e:
            logger.error(f"Failed to calculate list similarity: {e}")
            return 0.0

    def _calculate_similarity_confidence(
        self, store1_profile: Any, store2_profile: Any
    ) -> float:
        """
        Calculate confidence in similarity calculation.

        Args:
            store1_profile: First store profile
            store2_profile: Second store profile

        Returns:
            Confidence score between 0.0 and 1.0
        """
        try:
            # Calculate confidence based on data quality and completeness
            confidences = []

            # Data quality scores
            if hasattr(store1_profile, "data_quality_score"):
                confidences.append(store1_profile.data_quality_score)

            if hasattr(store2_profile, "data_quality_score"):
                confidences.append(store2_profile.data_quality_score)

            # Confidence scores
            if hasattr(store1_profile, "confidence_score"):
                confidences.append(store1_profile.confidence_score)

            if hasattr(store2_profile, "confidence_score"):
                confidences.append(store2_profile.confidence_score)

            # Product count confidence (more products = higher confidence)
            if hasattr(store1_profile, "characteristics") and hasattr(
                store1_profile.characteristics, "product_count"
            ):
                product_count1 = store1_profile.characteristics.product_count
                product_confidence1 = min(
                    1.0, product_count1 / 1000.0
                )  # Normalize to 1000 products
                confidences.append(product_confidence1)

            if hasattr(store2_profile, "characteristics") and hasattr(
                store2_profile.characteristics, "product_count"
            ):
                product_count2 = store2_profile.characteristics.product_count
                product_confidence2 = min(
                    1.0, product_count2 / 1000.0
                )  # Normalize to 1000 products
                confidences.append(product_confidence2)

            # Calculate average confidence
            if confidences:
                return statistics.mean(confidences)
            else:
                return 0.5  # Default confidence

        except Exception as e:
            logger.error(f"Failed to calculate similarity confidence: {e}")
            return 0.5

    def _create_empty_similarity(
        self, store_id_1: str, store_id_2: str
    ) -> StoreSimilarity:
        """
        Create empty similarity object.

        Args:
            store_id_1: First store ID
            store_id_2: Second store ID

        Returns:
            Empty StoreSimilarity object
        """
        return StoreSimilarity(
            store_id_1=store_id_1,
            store_id_2=store_id_2,
            overall_similarity=0.0,
            category_similarity=0.0,
            price_similarity=0.0,
            performance_similarity=0.0,
            search_similarity=0.0,
            confidence=0.0,
            comparison_date=datetime.now(),
        )

    def find_similar_stores(
        self,
        target_store_profile: Any,
        all_store_profiles: List[Any],
        limit: int = DEFAULT_SIMILARITY_LIMIT,
    ) -> List[StoreSimilarity]:
        """
        Find similar stores for a target store.

        Args:
            target_store_profile: Target store profile
            all_store_profiles: List of all store profiles
            limit: Maximum number of similar stores to return

        Returns:
            List of StoreSimilarity objects
        """
        try:
            similarities = []

            for store_profile in all_store_profiles:
                if store_profile.store_id == target_store_profile.store_id:
                    continue

                similarity = self.calculate_store_similarity(
                    target_store_profile, store_profile
                )
                similarities.append(similarity)

            # Sort by overall similarity (descending)
            similarities.sort(key=lambda x: x.overall_similarity, reverse=True)

            # Return top N similar stores
            return similarities[:limit]

        except Exception as e:
            logger.error(f"Failed to find similar stores: {e}")
            return []

    def get_similarity_summary(self, similarity: StoreSimilarity) -> Dict[str, Any]:
        """
        Get a summary of store similarity.

        Args:
            similarity: StoreSimilarity object

        Returns:
            Dictionary with similarity summary
        """
        return {
            "store_id_1": similarity.store_id_1,
            "store_id_2": similarity.store_id_2,
            "overall_similarity": round(similarity.overall_similarity, 3),
            "category_similarity": round(similarity.category_similarity, 3),
            "price_similarity": round(similarity.price_similarity, 3),
            "performance_similarity": round(similarity.performance_similarity, 3),
            "search_similarity": round(similarity.search_similarity, 3),
            "confidence": round(similarity.confidence, 3),
            "comparison_date": similarity.comparison_date.isoformat(),
        }
