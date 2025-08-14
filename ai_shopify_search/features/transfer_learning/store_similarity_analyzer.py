#!/usr/bin/env python3
"""
Store Similarity Analyzer Module

This module provides store similarity analysis functionality.
It handles the analysis of similarities between stores for transfer learning.
"""

import logging
import sqlite3
from datetime import datetime
from typing import Any, Dict, List, Optional

from .similarity_calculator import SimilarityCalculator, StoreSimilarity

logger = logging.getLogger(__name__)

# Constants
DEFAULT_DB_PATH = "data/databases/findly_consolidated.db"
DEFAULT_SIMILAR_STORES_LIMIT = 5

# Error Messages
ERROR_TARGET_STORE_NOT_FOUND = "Target store {store_id} not found"
ERROR_GETTING_STORE_PROFILES = "Error getting store profiles: {error}"


class StoreSimilarityAnalyzer:
    """
    Analyzer for store similarities.

    Provides methods for analyzing similarities between stores
    and finding similar stores for transfer learning.
    """

    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        """
        Initialize the store similarity analyzer.

        Args:
            db_path: Path to the database
        """
        self.db_path = db_path
        self.similarity_calculator = SimilarityCalculator()
        logger.info(f"Initialized StoreSimilarityAnalyzer with db_path: {db_path}")

    def find_similar_stores(
        self, target_store_id: str, limit: int = DEFAULT_SIMILAR_STORES_LIMIT
    ) -> List[StoreSimilarity]:
        """
        Find similar stores for a target store.

        Args:
            target_store_id: Target store ID
            limit: Maximum number of similar stores to return

        Returns:
            List of store similarities
        """
        try:
            # Get target store profile
            target_profile = self._get_target_profile(target_store_id)
            if not target_profile:
                logger.warning(
                    ERROR_TARGET_STORE_NOT_FOUND.format(store_id=target_store_id)
                )
                return []

            # Get other store profiles
            other_profiles = self._get_other_store_profiles(target_store_id)
            if not other_profiles:
                logger.warning("No other store profiles found")
                return []

            # Calculate similarities
            similarities = []
            for other_profile in other_profiles:
                similarity = self.similarity_calculator.calculate_store_similarity(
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

    def _get_target_profile(self, target_store_id: str) -> Optional[Any]:
        """
        Get target store profile.

        Args:
            target_store_id: Target store ID

        Returns:
            Store profile or None if not found
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute(
                    """
                    SELECT * FROM store_profiles WHERE store_id = ?
                """,
                    (target_store_id,),
                )

                row = cursor.fetchone()
                if row:
                    return self._row_to_store_profile(row)

                return None

        except Exception as e:
            logger.error(f"Error getting target profile for {target_store_id}: {e}")
            return None

    def _get_other_store_profiles(self, target_store_id: str) -> List[Any]:
        """
        Get all other store profiles from database.

        Args:
            target_store_id: Target store ID to exclude

        Returns:
            List of store profiles
        """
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
            logger.error(ERROR_GETTING_STORE_PROFILES.format(error=str(e)))
            return []

    def _row_to_store_profile(self, row) -> Optional[Any]:
        """
        Convert database row to store profile.

        Args:
            row: Database row

        Returns:
            Store profile object or None
        """
        try:
            # Create a simple store profile object
            class SimpleStoreProfile:
                def __init__(self, row_data):
                    self.store_id = row_data[0]
                    self.category_distribution = self._parse_json(row_data[1])
                    self.min_price = row_data[2] or 0
                    self.max_price = row_data[3] or 0
                    self.avg_price = row_data[4] or 0
                    self.product_count = row_data[5] or 0
                    self.performance_metrics = self._parse_json(row_data[6])
                    self.query_patterns = self._parse_json(row_data[7])
                    self.seasonal_distribution = self._parse_json(row_data[8])
                    self.user_behavior = self._parse_json(row_data[9])

                def _parse_json(self, json_str):
                    if not json_str:
                        return {}
                    try:
                        import json

                        return json.loads(json_str)
                    except:
                        return {}

                def get(self, key, default=None):
                    return getattr(self, key, default)

            return SimpleStoreProfile(row)

        except Exception as e:
            logger.error(f"Error converting row to store profile: {e}")
            return None

    def analyze_similarity_factors(
        self, store1_id: str, store2_id: str
    ) -> Dict[str, float]:
        """
        Analyze similarity factors between two stores.

        Args:
            store1_id: First store ID
            store2_id: Second store ID

        Returns:
            Dictionary of similarity factors
        """
        try:
            # Get both store profiles
            store1_profile = self._get_target_profile(store1_id)
            store2_profile = self._get_target_profile(store2_id)

            if not store1_profile or not store2_profile:
                return {}

            # Calculate similarity
            similarity = self.similarity_calculator.calculate_store_similarity(
                store1_profile, store2_profile
            )

            return similarity.similarity_factors

        except Exception as e:
            logger.error(
                f"Error analyzing similarity factors between {store1_id} and {store2_id}: {e}"
            )
            return {}

    def get_similarity_summary(self, target_store_id: str) -> Dict[str, Any]:
        """
        Get similarity summary for a target store.

        Args:
            target_store_id: Target store ID

        Returns:
            Similarity summary
        """
        try:
            similar_stores = self.find_similar_stores(target_store_id)

            if not similar_stores:
                return {
                    "target_store_id": target_store_id,
                    "similar_stores_count": 0,
                    "average_similarity": 0.0,
                    "similarity_range": {"min": 0.0, "max": 0.0},
                    "top_similarity_factors": {},
                }

            # Calculate summary statistics
            similarity_scores = [s.similarity_score for s in similar_stores]
            avg_similarity = sum(similarity_scores) / len(similarity_scores)

            # Get top similarity factors
            all_factors = {}
            for similarity in similar_stores:
                for factor, score in similarity.similarity_factors.items():
                    if factor not in all_factors:
                        all_factors[factor] = []
                    all_factors[factor].append(score)

            top_factors = {}
            for factor, scores in all_factors.items():
                top_factors[factor] = sum(scores) / len(scores)

            return {
                "target_store_id": target_store_id,
                "similar_stores_count": len(similar_stores),
                "average_similarity": avg_similarity,
                "similarity_range": {
                    "min": min(similarity_scores),
                    "max": max(similarity_scores),
                },
                "top_similarity_factors": dict(
                    sorted(top_factors.items(), key=lambda x: x[1], reverse=True)[:5]
                ),
            }

        except Exception as e:
            logger.error(f"Error getting similarity summary for {target_store_id}: {e}")
            return {
                "target_store_id": target_store_id,
                "error": str(e),
                "similar_stores_count": 0,
                "average_similarity": 0.0,
                "similarity_range": {"min": 0.0, "max": 0.0},
                "top_similarity_factors": {},
            }
