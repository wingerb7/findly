#!/usr/bin/env python3
"""
Store Profile Manager Module

This module provides unified store profile management functionality.
It combines store profile building, similarity analysis, and profile management.
"""

import json
import logging
import sqlite3
import statistics
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd

logger = logging.getLogger(__name__)

# Constants
DEFAULT_STORE_ID = "default_store"
DEFAULT_DB_PATH = "data/databases/findly_consolidated.db"
DEFAULT_SIMILAR_STORES_LIMIT = 5
PERFORMANCE_THRESHOLDS = {
    "success_rate": 0.7,
    "relevance_score": 0.6,
    "response_time": 2.0,
    "price_coherence": 0.5,
    "diversity_score": 0.4,
}


@dataclass
class StoreProfile:
    """Represents a store profile with comprehensive metrics."""

    store_id: str
    product_count: int
    price_range: Tuple[float, float]
    category_distribution: Dict[str, int]
    brand_distribution: Dict[str, int]
    material_distribution: Dict[str, int]
    color_distribution: Dict[str, int]
    avg_response_time_baseline: float
    avg_relevance_score_baseline: float
    price_filter_usage_rate: float
    fallback_usage_rate: float
    cache_hit_rate: float
    successful_query_patterns: List[str]
    problematic_query_patterns: List[str]
    recommended_improvements: List[str]
    avg_price_coherence: float
    avg_diversity_score: float
    avg_conversion_potential: float
    created_at: datetime
    last_updated: datetime


@dataclass
class StoreSimilarity:
    """Represents similarity between two stores."""

    store1_id: str
    store2_id: str
    similarity_score: float
    similarity_factors: Dict[str, float]
    confidence_score: float
    created_at: datetime


class StoreProfileManager:
    """
    Unified manager for store profiles.

    Provides methods for building, storing, retrieving, and analyzing
    store profiles, including similarity analysis for transfer learning.
    """

    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        """
        Initialize the store profile manager.

        Args:
            db_path: Path to the database
        """
        self.db_path = db_path
        logger.info(f"Initialized StoreProfileManager with db_path: {db_path}")

    # Store Profile Building Methods

    def build_store_profile(self, df: pd.DataFrame, store_id: str) -> StoreProfile:
        """
        Build a comprehensive store profile from benchmark results.

        Args:
            df: Benchmark results dataframe
            store_id: Store ID

        Returns:
            StoreProfile object
        """
        try:
            logger.info(f"Building store profile for {store_id}")

            # Calculate basic metrics
            performance_metrics = self._calculate_performance_metrics(df)
            distributions = self._calculate_distributions(df)
            price_range = self._estimate_price_range(df)

            # Identify patterns
            successful_patterns = self._identify_successful_patterns(df)
            problematic_patterns = self._identify_problematic_patterns(df)
            recommendations = self._generate_recommendations(df)

            # Calculate advanced metrics
            price_coherence = self._calculate_price_coherence(df)
            diversity_score = self._calculate_diversity_score(df)
            conversion_potential = self._calculate_conversion_potential(df)

            profile = StoreProfile(
                store_id=store_id,
                product_count=len(df),
                price_range=price_range,
                category_distribution=distributions.get("category", {}),
                brand_distribution=distributions.get("brand", {}),
                material_distribution=distributions.get("material", {}),
                color_distribution=distributions.get("color", {}),
                avg_response_time_baseline=performance_metrics.get(
                    "avg_response_time", 0.0
                ),
                avg_relevance_score_baseline=performance_metrics.get(
                    "avg_relevance_score", 0.0
                ),
                price_filter_usage_rate=performance_metrics.get(
                    "price_filter_usage_rate", 0.0
                ),
                fallback_usage_rate=performance_metrics.get("fallback_usage_rate", 0.0),
                cache_hit_rate=performance_metrics.get("cache_hit_rate", 0.0),
                successful_query_patterns=successful_patterns,
                problematic_query_patterns=problematic_patterns,
                recommended_improvements=recommendations,
                avg_price_coherence=price_coherence,
                avg_diversity_score=diversity_score,
                avg_conversion_potential=conversion_potential,
                created_at=datetime.now(),
                last_updated=datetime.now(),
            )

            logger.info(f"Built store profile for {store_id} with {len(df)} products")
            return profile

        except Exception as e:
            logger.error(f"Error building store profile for {store_id}: {e}")
            return self._create_default_profile(store_id)

    def _calculate_performance_metrics(self, df: pd.DataFrame) -> Dict[str, float]:
        """Calculate performance metrics from benchmark results."""
        try:
            metrics = {}

            # Basic performance metrics
            if "response_time" in df.columns:
                metrics["avg_response_time"] = df["response_time"].mean()

            if "relevance_score" in df.columns:
                metrics["avg_relevance_score"] = df["relevance_score"].mean()

            if "success_rate" in df.columns:
                metrics["avg_success_rate"] = df["success_rate"].mean()

            # Usage metrics
            if "price_filter_used" in df.columns:
                metrics["price_filter_usage_rate"] = df["price_filter_used"].mean()

            if "fallback_used" in df.columns:
                metrics["fallback_usage_rate"] = df["fallback_used"].mean()

            if "cache_hit" in df.columns:
                metrics["cache_hit_rate"] = df["cache_hit"].mean()

            return metrics

        except Exception as e:
            logger.error(f"Error calculating performance metrics: {e}")
            return {}

    def _calculate_distributions(self, df: pd.DataFrame) -> Dict[str, Dict[str, int]]:
        """Calculate distributions for various attributes."""
        try:
            distributions = {}

            # Category distribution
            if "category" in df.columns:
                distributions["category"] = df["category"].value_counts().to_dict()

            # Brand distribution
            if "brand" in df.columns:
                distributions["brand"] = df["brand"].value_counts().to_dict()

            # Material distribution
            if "material" in df.columns:
                distributions["material"] = df["material"].value_counts().to_dict()

            # Color distribution
            if "color" in df.columns:
                distributions["color"] = df["color"].value_counts().to_dict()

            return distributions

        except Exception as e:
            logger.error(f"Error calculating distributions: {e}")
            return {}

    def _estimate_price_range(self, df: pd.DataFrame) -> Tuple[float, float]:
        """Estimate price range from benchmark results."""
        try:
            if "price" in df.columns:
                min_price = df["price"].min()
                max_price = df["price"].max()
                return (min_price, max_price)

            return (0.0, 0.0)

        except Exception as e:
            logger.error(f"Error estimating price range: {e}")
            return (0.0, 0.0)

    def _identify_successful_patterns(self, df: pd.DataFrame) -> List[str]:
        """Identify successful query patterns."""
        try:
            successful_patterns = []

            if "query_pattern" in df.columns and "success_rate" in df.columns:
                # Find patterns with high success rate
                successful_df = df[
                    df["success_rate"] >= PERFORMANCE_THRESHOLDS["success_rate"]
                ]
                patterns = successful_df["query_pattern"].unique()
                successful_patterns = list(patterns)[:10]  # Limit to top 10

            return successful_patterns

        except Exception as e:
            logger.error(f"Error identifying successful patterns: {e}")
            return []

    def _identify_problematic_patterns(self, df: pd.DataFrame) -> List[str]:
        """Identify problematic query patterns."""
        try:
            problematic_patterns = []

            if "query_pattern" in df.columns and "success_rate" in df.columns:
                # Find patterns with low success rate
                problematic_df = df[
                    df["success_rate"] < PERFORMANCE_THRESHOLDS["success_rate"]
                ]
                patterns = problematic_df["query_pattern"].unique()
                problematic_patterns = list(patterns)[:10]  # Limit to top 10

            return problematic_patterns

        except Exception as e:
            logger.error(f"Error identifying problematic patterns: {e}")
            return []

    def _generate_recommendations(self, df: pd.DataFrame) -> List[str]:
        """Generate improvement recommendations."""
        try:
            recommendations = []

            # Analyze performance gaps
            if "success_rate" in df.columns:
                avg_success_rate = df["success_rate"].mean()
                if avg_success_rate < PERFORMANCE_THRESHOLDS["success_rate"]:
                    recommendations.append(
                        "Improve query success rate through better pattern matching"
                    )

            if "response_time" in df.columns:
                avg_response_time = df["response_time"].mean()
                if avg_response_time > PERFORMANCE_THRESHOLDS["response_time"]:
                    recommendations.append(
                        "Optimize response time through caching and indexing"
                    )

            if "relevance_score" in df.columns:
                avg_relevance = df["relevance_score"].mean()
                if avg_relevance < PERFORMANCE_THRESHOLDS["relevance_score"]:
                    recommendations.append("Enhance relevance scoring algorithm")

            # Add general recommendations
            if len(recommendations) == 0:
                recommendations.append("Monitor performance metrics regularly")
                recommendations.append("Implement A/B testing for query patterns")

            return recommendations

        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            return ["Monitor performance metrics regularly"]

    def _calculate_price_coherence(self, df: pd.DataFrame) -> float:
        """Calculate price coherence score."""
        try:
            if "price" in df.columns and "category" in df.columns:
                # Calculate price variance within categories
                category_price_vars = df.groupby("category")["price"].var()
                avg_variance = category_price_vars.mean()

                # Convert to coherence score (lower variance = higher coherence)
                coherence = 1.0 / (1.0 + avg_variance)
                return min(1.0, coherence)

            return 0.5

        except Exception as e:
            logger.error(f"Error calculating price coherence: {e}")
            return 0.5

    def _calculate_diversity_score(self, df: pd.DataFrame) -> float:
        """Calculate diversity score."""
        try:
            diversity_scores = []

            # Category diversity
            if "category" in df.columns:
                category_counts = df["category"].value_counts()
                category_diversity = 1.0 - (category_counts.max() / len(df))
                diversity_scores.append(category_diversity)

            # Brand diversity
            if "brand" in df.columns:
                brand_counts = df["brand"].value_counts()
                brand_diversity = 1.0 - (brand_counts.max() / len(df))
                diversity_scores.append(brand_diversity)

            # Color diversity
            if "color" in df.columns:
                color_counts = df["color"].value_counts()
                color_diversity = 1.0 - (color_counts.max() / len(df))
                diversity_scores.append(color_diversity)

            return statistics.mean(diversity_scores) if diversity_scores else 0.5

        except Exception as e:
            logger.error(f"Error calculating diversity score: {e}")
            return 0.5

    def _calculate_conversion_potential(self, df: pd.DataFrame) -> float:
        """Calculate conversion potential score."""
        try:
            potential_factors = []

            # Success rate factor
            if "success_rate" in df.columns:
                avg_success_rate = df["success_rate"].mean()
                potential_factors.append(avg_success_rate)

            # Relevance score factor
            if "relevance_score" in df.columns:
                avg_relevance = df["relevance_score"].mean()
                potential_factors.append(avg_relevance)

            # Price coherence factor
            price_coherence = self._calculate_price_coherence(df)
            potential_factors.append(price_coherence)

            # Diversity factor
            diversity_score = self._calculate_diversity_score(df)
            potential_factors.append(diversity_score)

            return statistics.mean(potential_factors) if potential_factors else 0.5

        except Exception as e:
            logger.error(f"Error calculating conversion potential: {e}")
            return 0.5

    def _create_default_profile(self, store_id: str) -> StoreProfile:
        """Create a default store profile."""
        return StoreProfile(
            store_id=store_id,
            product_count=0,
            price_range=(0.0, 0.0),
            category_distribution={},
            brand_distribution={},
            material_distribution={},
            color_distribution={},
            avg_response_time_baseline=0.0,
            avg_relevance_score_baseline=0.0,
            price_filter_usage_rate=0.0,
            fallback_usage_rate=0.0,
            cache_hit_rate=0.0,
            successful_query_patterns=[],
            problematic_query_patterns=[],
            recommended_improvements=["Monitor performance metrics regularly"],
            avg_price_coherence=0.5,
            avg_diversity_score=0.5,
            avg_conversion_potential=0.5,
            created_at=datetime.now(),
            last_updated=datetime.now(),
        )

    # Store Profile Storage and Retrieval Methods

    def save_store_profile(self, profile: StoreProfile) -> bool:
        """Save store profile to database."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # Convert profile to dictionary
                profile_dict = {
                    "store_id": profile.store_id,
                    "product_count": profile.product_count,
                    "price_range_min": profile.price_range[0],
                    "price_range_max": profile.price_range[1],
                    "category_distribution": json.dumps(profile.category_distribution),
                    "brand_distribution": json.dumps(profile.brand_distribution),
                    "material_distribution": json.dumps(profile.material_distribution),
                    "color_distribution": json.dumps(profile.color_distribution),
                    "avg_response_time_baseline": profile.avg_response_time_baseline,
                    "avg_relevance_score_baseline": profile.avg_relevance_score_baseline,
                    "price_filter_usage_rate": profile.price_filter_usage_rate,
                    "fallback_usage_rate": profile.fallback_usage_rate,
                    "cache_hit_rate": profile.cache_hit_rate,
                    "successful_query_patterns": json.dumps(
                        profile.successful_query_patterns
                    ),
                    "problematic_query_patterns": json.dumps(
                        profile.problematic_query_patterns
                    ),
                    "recommended_improvements": json.dumps(
                        profile.recommended_improvements
                    ),
                    "avg_price_coherence": profile.avg_price_coherence,
                    "avg_diversity_score": profile.avg_diversity_score,
                    "avg_conversion_potential": profile.avg_conversion_potential,
                    "created_at": profile.created_at.isoformat(),
                    "last_updated": profile.last_updated.isoformat(),
                }

                # Insert or update profile
                cursor.execute(
                    """
                    INSERT OR REPLACE INTO store_profiles 
                    (store_id, product_count, price_range_min, price_range_max, 
                     category_distribution, brand_distribution, material_distribution, 
                     color_distribution, avg_response_time_baseline, avg_relevance_score_baseline,
                     price_filter_usage_rate, fallback_usage_rate, cache_hit_rate,
                     successful_query_patterns, problematic_query_patterns, recommended_improvements,
                     avg_price_coherence, avg_diversity_score, avg_conversion_potential,
                     created_at, last_updated)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                    tuple(profile_dict.values()),
                )

                conn.commit()
                logger.info(f"Saved store profile for {profile.store_id}")
                return True

        except Exception as e:
            logger.error(f"Error saving store profile for {profile.store_id}: {e}")
            return False

    def get_store_profile(self, store_id: str) -> Optional[StoreProfile]:
        """Get store profile from database."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute(
                    """
                    SELECT * FROM store_profiles WHERE store_id = ?
                """,
                    (store_id,),
                )

                row = cursor.fetchone()
                if row:
                    return self._row_to_store_profile(row)

                return None

        except Exception as e:
            logger.error(f"Error getting store profile for {store_id}: {e}")
            return None

    def _row_to_store_profile(self, row) -> Optional[StoreProfile]:
        """Convert database row to StoreProfile object."""
        try:
            return StoreProfile(
                store_id=row[0],
                product_count=row[1],
                price_range=(row[2], row[3]),
                category_distribution=json.loads(row[4]) if row[4] else {},
                brand_distribution=json.loads(row[5]) if row[5] else {},
                material_distribution=json.loads(row[6]) if row[6] else {},
                color_distribution=json.loads(row[7]) if row[7] else {},
                avg_response_time_baseline=row[8],
                avg_relevance_score_baseline=row[9],
                price_filter_usage_rate=row[10],
                fallback_usage_rate=row[11],
                cache_hit_rate=row[12],
                successful_query_patterns=json.loads(row[13]) if row[13] else [],
                problematic_query_patterns=json.loads(row[14]) if row[14] else [],
                recommended_improvements=json.loads(row[15]) if row[15] else [],
                avg_price_coherence=row[16],
                avg_diversity_score=row[17],
                avg_conversion_potential=row[18],
                created_at=datetime.fromisoformat(row[19]),
                last_updated=datetime.fromisoformat(row[20]),
            )
        except Exception as e:
            logger.error(f"Error converting row to store profile: {e}")
            return None

    # Similarity Analysis Methods

    def find_similar_stores(
        self, target_store_id: str, limit: int = DEFAULT_SIMILAR_STORES_LIMIT
    ) -> List[StoreSimilarity]:
        """Find similar stores for a target store."""
        try:
            # Get target store profile
            target_profile = self.get_store_profile(target_store_id)
            if not target_profile:
                logger.warning(f"Target store {target_store_id} not found")
                return []

            # Get other store profiles
            other_profiles = self._get_other_store_profiles(target_store_id)
            if not other_profiles:
                logger.warning("No other store profiles found")
                return []

            # Calculate similarities
            similarities = []
            for other_profile in other_profiles:
                similarity = self._calculate_store_similarity(
                    target_profile, other_profile
                )
                similarities.append(similarity)

            # Sort by similarity score and limit results
            similarities.sort(key=lambda x: x.similarity_score, reverse=True)
            top_similarities = similarities[:limit]

            logger.info(
                f"Found {len(top_similarities)} similar stores for {target_store_id}"
            )
            return top_similarities

        except Exception as e:
            logger.error(f"Error finding similar stores for {target_store_id}: {e}")
            return []

    def _get_other_store_profiles(self, target_store_id: str) -> List[StoreProfile]:
        """Get all store profiles except the target."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute(
                    """
                    SELECT * FROM store_profiles WHERE store_id != ?
                """,
                    (target_store_id,),
                )

                profiles = []
                for row in cursor.fetchall():
                    profile = self._row_to_store_profile(row)
                    if profile:
                        profiles.append(profile)

                return profiles

        except Exception as e:
            logger.error(f"Error getting other store profiles: {e}")
            return []

    def _calculate_store_similarity(
        self, profile1: StoreProfile, profile2: StoreProfile
    ) -> StoreSimilarity:
        """Calculate similarity between two store profiles."""
        try:
            similarity_factors = {}

            # Price range similarity
            price_similarity = self._calculate_price_range_similarity(
                profile1.price_range, profile2.price_range
            )
            similarity_factors["price_range"] = price_similarity

            # Category distribution similarity
            category_similarity = self._calculate_distribution_similarity(
                profile1.category_distribution, profile2.category_distribution
            )
            similarity_factors["category"] = category_similarity

            # Brand distribution similarity
            brand_similarity = self._calculate_distribution_similarity(
                profile1.brand_distribution, profile2.brand_distribution
            )
            similarity_factors["brand"] = brand_similarity

            # Performance similarity
            performance_similarity = self._calculate_performance_similarity(
                profile1, profile2
            )
            similarity_factors["performance"] = performance_similarity

            # Calculate overall similarity score
            similarity_score = statistics.mean(similarity_factors.values())

            # Calculate confidence score
            confidence_score = self._calculate_similarity_confidence(similarity_factors)

            return StoreSimilarity(
                store1_id=profile1.store_id,
                store2_id=profile2.store_id,
                similarity_score=similarity_score,
                similarity_factors=similarity_factors,
                confidence_score=confidence_score,
                created_at=datetime.now(),
            )

        except Exception as e:
            logger.error(f"Error calculating store similarity: {e}")
            return StoreSimilarity(
                store1_id=profile1.store_id,
                store2_id=profile2.store_id,
                similarity_score=0.0,
                similarity_factors={},
                confidence_score=0.0,
                created_at=datetime.now(),
            )

    def _calculate_price_range_similarity(
        self, range1: Tuple[float, float], range2: Tuple[float, float]
    ) -> float:
        """Calculate similarity between price ranges."""
        try:
            # Calculate overlap
            min1, max1 = range1
            min2, max2 = range2

            overlap_start = max(min1, min2)
            overlap_end = min(max1, max2)

            if overlap_end <= overlap_start:
                return 0.0

            overlap_size = overlap_end - overlap_start
            total_size = (max1 - min1) + (max2 - min2) - overlap_size

            return overlap_size / total_size if total_size > 0 else 0.0

        except Exception as e:
            logger.error(f"Error calculating price range similarity: {e}")
            return 0.0

    def _calculate_distribution_similarity(
        self, dist1: Dict[str, int], dist2: Dict[str, int]
    ) -> float:
        """Calculate similarity between distributions."""
        try:
            # Get all unique keys
            all_keys = set(dist1.keys()) | set(dist2.keys())

            if not all_keys:
                return 1.0  # Both empty distributions are similar

            # Calculate cosine similarity
            dot_product = 0
            norm1 = 0
            norm2 = 0

            for key in all_keys:
                val1 = dist1.get(key, 0)
                val2 = dist2.get(key, 0)

                dot_product += val1 * val2
                norm1 += val1 * val1
                norm2 += val2 * val2

            if norm1 == 0 or norm2 == 0:
                return 0.0

            return dot_product / (norm1**0.5 * norm2**0.5)

        except Exception as e:
            logger.error(f"Error calculating distribution similarity: {e}")
            return 0.0

    def _calculate_performance_similarity(
        self, profile1: StoreProfile, profile2: StoreProfile
    ) -> float:
        """Calculate similarity between performance metrics."""
        try:
            # Calculate differences for each metric
            response_time_diff = abs(
                profile1.avg_response_time_baseline
                - profile2.avg_response_time_baseline
            )
            relevance_diff = abs(
                profile1.avg_relevance_score_baseline
                - profile2.avg_relevance_score_baseline
            )
            price_coherence_diff = abs(
                profile1.avg_price_coherence - profile2.avg_price_coherence
            )
            diversity_diff = abs(
                profile1.avg_diversity_score - profile2.avg_diversity_score
            )

            # Convert to similarity scores (lower difference = higher similarity)
            response_time_similarity = 1.0 / (1.0 + response_time_diff)
            relevance_similarity = 1.0 - relevance_diff
            price_coherence_similarity = 1.0 - price_coherence_diff
            diversity_similarity = 1.0 - diversity_diff

            # Average the similarities
            return statistics.mean(
                [
                    response_time_similarity,
                    relevance_similarity,
                    price_coherence_similarity,
                    diversity_similarity,
                ]
            )

        except Exception as e:
            logger.error(f"Error calculating performance similarity: {e}")
            return 0.5

    def _calculate_similarity_confidence(
        self, similarity_factors: Dict[str, float]
    ) -> float:
        """Calculate confidence score for similarity calculation."""
        try:
            # Higher confidence when we have more factors and they're more consistent
            factor_count = len(similarity_factors)
            factor_variance = (
                statistics.variance(similarity_factors.values())
                if factor_count > 1
                else 0
            )

            # Confidence increases with more factors and decreases with variance
            confidence = min(1.0, factor_count / 4.0) * (1.0 - factor_variance)
            return max(0.0, confidence)

        except Exception as e:
            logger.error(f"Error calculating similarity confidence: {e}")
            return 0.5
