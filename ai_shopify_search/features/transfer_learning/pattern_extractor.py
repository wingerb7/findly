#!/usr/bin/env python3
"""
Pattern Extractor Module

This module provides pattern extraction functionality for transfer learning.
It handles the extraction of transferable patterns from store profiles.
"""

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class TransferablePattern:
    """Represents a transferable pattern from one store to another."""

    pattern_type: str
    pattern_data: Dict[str, Any]
    source_store_id: str
    success_rate: float
    applicability_score: float
    transfer_confidence: float
    last_updated: datetime


class PatternExtractor:
    """
    Extractor for transferable patterns from store profiles.

    Provides methods for extracting various types of patterns
    that can be transferred between similar stores.
    """

    def __init__(self):
        """Initialize the pattern extractor."""
        logger.info("Initialized PatternExtractor")

    def extract_transferable_patterns(
        self, source_store_id: str, store_profile: Any
    ) -> List[TransferablePattern]:
        """
        Extract transferable patterns from a store profile.

        Args:
            source_store_id: Source store ID
            store_profile: Store profile data

        Returns:
            List of transferable patterns
        """
        try:
            patterns = []

            # Extract different types of patterns
            patterns.extend(
                self._extract_category_patterns(source_store_id, store_profile)
            )
            patterns.extend(
                self._extract_price_patterns(source_store_id, store_profile)
            )
            patterns.extend(
                self._extract_performance_patterns(source_store_id, store_profile)
            )
            patterns.extend(
                self._extract_query_patterns(source_store_id, store_profile)
            )
            patterns.extend(
                self._extract_behavior_patterns(source_store_id, store_profile)
            )

            logger.debug(
                f"Extracted {len(patterns)} patterns from store {source_store_id}"
            )
            return patterns

        except Exception as e:
            logger.error(f"Error extracting patterns from store {source_store_id}: {e}")
            return []

    def _extract_category_patterns(
        self, source_store_id: str, store_profile: Any
    ) -> List[TransferablePattern]:
        """
        Extract category-related patterns.

        Args:
            source_store_id: Source store ID
            store_profile: Store profile data

        Returns:
            List of category patterns
        """
        try:
            patterns = []
            category_distribution = store_profile.get("category_distribution", {})

            if not category_distribution:
                return patterns

            # Extract top categories pattern
            top_categories = sorted(
                category_distribution.items(), key=lambda x: x[1], reverse=True
            )[:5]
            if top_categories:
                patterns.append(
                    TransferablePattern(
                        pattern_type="top_categories",
                        pattern_data={
                            "categories": [cat for cat, _ in top_categories],
                            "distribution": dict(top_categories),
                        },
                        source_store_id=source_store_id,
                        success_rate=0.8,
                        applicability_score=0.7,
                        transfer_confidence=0.6,
                        last_updated=datetime.now(),
                    )
                )

            # Extract category diversity pattern
            category_count = len(category_distribution)
            if category_count > 0:
                patterns.append(
                    TransferablePattern(
                        pattern_type="category_diversity",
                        pattern_data={
                            "category_count": category_count,
                            "diversity_score": min(category_count / 10.0, 1.0),
                        },
                        source_store_id=source_store_id,
                        success_rate=0.7,
                        applicability_score=0.6,
                        transfer_confidence=0.5,
                        last_updated=datetime.now(),
                    )
                )

            return patterns

        except Exception as e:
            logger.error(f"Error extracting category patterns: {e}")
            return []

    def _extract_price_patterns(
        self, source_store_id: str, store_profile: Any
    ) -> List[TransferablePattern]:
        """
        Extract price-related patterns.

        Args:
            source_store_id: Source store ID
            store_profile: Store profile data

        Returns:
            List of price patterns
        """
        try:
            patterns = []

            min_price = store_profile.get("min_price", 0)
            max_price = store_profile.get("max_price", 0)
            avg_price = store_profile.get("avg_price", 0)

            if max_price > 0:
                # Extract price range pattern
                patterns.append(
                    TransferablePattern(
                        pattern_type="price_range",
                        pattern_data={
                            "min_price": min_price,
                            "max_price": max_price,
                            "avg_price": avg_price,
                            "price_range": max_price - min_price,
                        },
                        source_store_id=source_store_id,
                        success_rate=0.8,
                        applicability_score=0.8,
                        transfer_confidence=0.7,
                        last_updated=datetime.now(),
                    )
                )

                # Extract price positioning pattern
                price_position = (
                    "premium"
                    if avg_price > 200
                    else "mid-range" if avg_price > 50 else "budget"
                )
                patterns.append(
                    TransferablePattern(
                        pattern_type="price_positioning",
                        pattern_data={
                            "price_position": price_position,
                            "avg_price": avg_price,
                        },
                        source_store_id=source_store_id,
                        success_rate=0.7,
                        applicability_score=0.6,
                        transfer_confidence=0.5,
                        last_updated=datetime.now(),
                    )
                )

            return patterns

        except Exception as e:
            logger.error(f"Error extracting price patterns: {e}")
            return []

    def _extract_performance_patterns(
        self, source_store_id: str, store_profile: Any
    ) -> List[TransferablePattern]:
        """
        Extract performance-related patterns.

        Args:
            source_store_id: Source store ID
            store_profile: Store profile data

        Returns:
            List of performance patterns
        """
        try:
            patterns = []
            performance_metrics = store_profile.get("performance_metrics", {})

            if not performance_metrics:
                return patterns

            # Extract search performance pattern
            avg_search_time = performance_metrics.get("avg_search_time", 0)
            if avg_search_time > 0:
                patterns.append(
                    TransferablePattern(
                        pattern_type="search_performance",
                        pattern_data={
                            "avg_search_time": avg_search_time,
                            "performance_level": (
                                "fast"
                                if avg_search_time < 1.0
                                else "medium" if avg_search_time < 2.0 else "slow"
                            ),
                        },
                        source_store_id=source_store_id,
                        success_rate=0.8,
                        applicability_score=0.7,
                        transfer_confidence=0.6,
                        last_updated=datetime.now(),
                    )
                )

            # Extract conversion pattern
            conversion_rate = performance_metrics.get("conversion_rate", 0)
            if conversion_rate > 0:
                patterns.append(
                    TransferablePattern(
                        pattern_type="conversion_pattern",
                        pattern_data={
                            "conversion_rate": conversion_rate,
                            "conversion_level": (
                                "high"
                                if conversion_rate > 0.05
                                else "medium" if conversion_rate > 0.02 else "low"
                            ),
                        },
                        source_store_id=source_store_id,
                        success_rate=0.9,
                        applicability_score=0.8,
                        transfer_confidence=0.7,
                        last_updated=datetime.now(),
                    )
                )

            return patterns

        except Exception as e:
            logger.error(f"Error extracting performance patterns: {e}")
            return []

    def _extract_query_patterns(
        self, source_store_id: str, store_profile: Any
    ) -> List[TransferablePattern]:
        """
        Extract query-related patterns.

        Args:
            source_store_id: Source store ID
            store_profile: Store profile data

        Returns:
            List of query patterns
        """
        try:
            patterns = []
            query_patterns = store_profile.get("query_patterns", {})

            if not query_patterns:
                return patterns

            # Extract popular queries pattern
            popular_queries = sorted(
                query_patterns.items(), key=lambda x: x[1], reverse=True
            )[:10]
            if popular_queries:
                patterns.append(
                    TransferablePattern(
                        pattern_type="popular_queries",
                        pattern_data={
                            "queries": [query for query, _ in popular_queries],
                            "frequencies": dict(popular_queries),
                        },
                        source_store_id=source_store_id,
                        success_rate=0.7,
                        applicability_score=0.6,
                        transfer_confidence=0.5,
                        last_updated=datetime.now(),
                    )
                )

            # Extract query complexity pattern
            avg_query_length = (
                sum(len(query) for query in query_patterns.keys()) / len(query_patterns)
                if query_patterns
                else 0
            )
            if avg_query_length > 0:
                patterns.append(
                    TransferablePattern(
                        pattern_type="query_complexity",
                        pattern_data={
                            "avg_query_length": avg_query_length,
                            "complexity_level": (
                                "complex"
                                if avg_query_length > 20
                                else "medium" if avg_query_length > 10 else "simple"
                            ),
                        },
                        source_store_id=source_store_id,
                        success_rate=0.6,
                        applicability_score=0.5,
                        transfer_confidence=0.4,
                        last_updated=datetime.now(),
                    )
                )

            return patterns

        except Exception as e:
            logger.error(f"Error extracting query patterns: {e}")
            return []

    def _extract_behavior_patterns(
        self, source_store_id: str, store_profile: Any
    ) -> List[TransferablePattern]:
        """
        Extract behavior-related patterns.

        Args:
            source_store_id: Source store ID
            store_profile: Store profile data

        Returns:
            List of behavior patterns
        """
        try:
            patterns = []

            # Extract seasonal behavior pattern
            seasonal_data = store_profile.get("seasonal_distribution", {})
            if seasonal_data:
                patterns.append(
                    TransferablePattern(
                        pattern_type="seasonal_behavior",
                        pattern_data={
                            "seasonal_distribution": seasonal_data,
                            "peak_season": (
                                max(seasonal_data.items(), key=lambda x: x[1])[0]
                                if seasonal_data
                                else None
                            ),
                        },
                        source_store_id=source_store_id,
                        success_rate=0.8,
                        applicability_score=0.7,
                        transfer_confidence=0.6,
                        last_updated=datetime.now(),
                    )
                )

            # Extract user behavior pattern
            user_behavior = store_profile.get("user_behavior", {})
            if user_behavior:
                patterns.append(
                    TransferablePattern(
                        pattern_type="user_behavior",
                        pattern_data={
                            "behavior_metrics": user_behavior,
                            "primary_behavior": (
                                max(user_behavior.items(), key=lambda x: x[1])[0]
                                if user_behavior
                                else None
                            ),
                        },
                        source_store_id=source_store_id,
                        success_rate=0.7,
                        applicability_score=0.6,
                        transfer_confidence=0.5,
                        last_updated=datetime.now(),
                    )
                )

            return patterns

        except Exception as e:
            logger.error(f"Error extracting behavior patterns: {e}")
            return []
