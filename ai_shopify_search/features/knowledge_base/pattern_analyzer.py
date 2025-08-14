#!/usr/bin/env python3
"""
Pattern Analyzer Module

This module provides unified pattern analysis functionality.
It combines query pattern analysis and transfer pattern extraction.
"""

import logging
import statistics
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional

import pandas as pd

logger = logging.getLogger(__name__)


@dataclass
class QueryPattern:
    """Represents a query pattern with performance metrics."""

    pattern_type: str
    pattern_text: str
    success_rate: float
    avg_relevance_score: float
    total_usage: int
    avg_response_time: float
    price_filter_usage_rate: float
    fallback_usage_rate: float
    complexity_score: float
    last_updated: datetime


@dataclass
class TransferablePattern:
    """Represents a transferable pattern for transfer learning."""

    pattern_type: str
    pattern_text: str
    source_store_id: str
    success_rate: float
    avg_relevance_score: float
    transfer_potential: float
    confidence_score: float
    usage_count: int
    last_updated: datetime


class PatternAnalyzer:
    """
    Unified analyzer for query patterns and transferable patterns.

    Provides methods for extracting, analyzing, and managing patterns
    for both query optimization and transfer learning.
    """

    def __init__(self):
        """Initialize the pattern analyzer."""
        logger.info("Initialized PatternAnalyzer")

    # Query Pattern Analysis Methods

    def extract_query_patterns(self, df: pd.DataFrame) -> List[QueryPattern]:
        """
        Extract query patterns from benchmark results.

        Args:
            df: Benchmark results dataframe

        Returns:
            List of QueryPattern objects
        """
        try:
            patterns = []

            if "query_pattern" not in df.columns:
                logger.warning("No query_pattern column found in dataframe")
                return patterns

            # Group by query pattern
            pattern_groups = df.groupby("query_pattern")

            for pattern_text, group in pattern_groups:
                pattern = self._create_query_pattern(pattern_text, group)
                if pattern:
                    patterns.append(pattern)

            # Sort by success rate
            patterns.sort(key=lambda x: x.success_rate, reverse=True)

            logger.info(f"Extracted {len(patterns)} query patterns")
            return patterns

        except Exception as e:
            logger.error(f"Error extracting query patterns: {e}")
            return []

    def _create_query_pattern(
        self, pattern_text: str, group: pd.DataFrame
    ) -> Optional[QueryPattern]:
        """
        Create a QueryPattern object from a pattern group.

        Args:
            pattern_text: Pattern text
            group: DataFrame group for this pattern

        Returns:
            QueryPattern object or None
        """
        try:
            # Calculate basic metrics
            success_rate = (
                group["success_rate"].mean() if "success_rate" in group.columns else 0.0
            )
            avg_relevance_score = (
                group["relevance_score"].mean()
                if "relevance_score" in group.columns
                else 0.0
            )
            total_usage = len(group)
            avg_response_time = (
                group["response_time"].mean()
                if "response_time" in group.columns
                else 0.0
            )

            # Calculate usage rates
            price_filter_usage_rate = (
                group["price_filter_used"].mean()
                if "price_filter_used" in group.columns
                else 0.0
            )
            fallback_usage_rate = (
                group["fallback_used"].mean()
                if "fallback_used" in group.columns
                else 0.0
            )

            # Calculate complexity score
            complexity_score = self._calculate_complexity_score(pattern_text, group)

            # Determine pattern type
            pattern_type = self._determine_pattern_type(pattern_text, group)

            return QueryPattern(
                pattern_type=pattern_type,
                pattern_text=pattern_text,
                success_rate=success_rate,
                avg_relevance_score=avg_relevance_score,
                total_usage=total_usage,
                avg_response_time=avg_response_time,
                price_filter_usage_rate=price_filter_usage_rate,
                fallback_usage_rate=fallback_usage_rate,
                complexity_score=complexity_score,
                last_updated=datetime.now(),
            )

        except Exception as e:
            logger.error(f"Error creating query pattern for {pattern_text}: {e}")
            return None

    def _calculate_complexity_score(
        self, pattern_text: str, group: pd.DataFrame
    ) -> float:
        """
        Calculate complexity score for a query pattern.

        Args:
            pattern_text: Pattern text
            group: DataFrame group for this pattern

        Returns:
            Complexity score between 0.0 and 1.0
        """
        try:
            complexity_factors = []

            # Text length factor
            text_length = len(pattern_text)
            length_complexity = min(text_length / 100.0, 1.0)
            complexity_factors.append(length_complexity)

            # Word count factor
            word_count = len(pattern_text.split())
            word_complexity = min(word_count / 10.0, 1.0)
            complexity_factors.append(word_complexity)

            # Special characters factor
            special_chars = sum(
                1 for c in pattern_text if not c.isalnum() and not c.isspace()
            )
            char_complexity = min(special_chars / 5.0, 1.0)
            complexity_factors.append(char_complexity)

            # Response time factor
            if "response_time" in group.columns:
                avg_response_time = group["response_time"].mean()
                time_complexity = min(avg_response_time / 5.0, 1.0)
                complexity_factors.append(time_complexity)

            # Calculate average complexity
            complexity_score = (
                statistics.mean(complexity_factors) if complexity_factors else 0.5
            )
            return min(1.0, complexity_score)

        except Exception as e:
            logger.error(f"Error calculating complexity score: {e}")
            return 0.5

    def _determine_pattern_type(self, pattern_text: str, group: pd.DataFrame) -> str:
        """
        Determine the type of query pattern.

        Args:
            pattern_text: Pattern text
            group: DataFrame group for this pattern

        Returns:
            Pattern type
        """
        try:
            pattern_lower = pattern_text.lower()

            # Check for price-related patterns
            price_keywords = [
                "price",
                "cost",
                "cheap",
                "expensive",
                "budget",
                "affordable",
            ]
            if any(keyword in pattern_lower for keyword in price_keywords):
                return "price_based"

            # Check for category-based patterns
            category_keywords = ["category", "type", "kind", "style"]
            if any(keyword in pattern_lower for keyword in category_keywords):
                return "category_based"

            # Check for brand-based patterns
            brand_keywords = ["brand", "make", "manufacturer"]
            if any(keyword in pattern_lower for keyword in brand_keywords):
                return "brand_based"

            # Check for color-based patterns
            color_keywords = [
                "color",
                "colour",
                "red",
                "blue",
                "green",
                "black",
                "white",
            ]
            if any(keyword in pattern_lower for keyword in color_keywords):
                return "color_based"

            # Check for material-based patterns
            material_keywords = [
                "material",
                "fabric",
                "leather",
                "cotton",
                "wood",
                "metal",
            ]
            if any(keyword in pattern_lower for keyword in material_keywords):
                return "material_based"

            # Check for size-based patterns
            size_keywords = ["size", "large", "small", "medium", "big", "tiny"]
            if any(keyword in pattern_lower for keyword in size_keywords):
                return "size_based"

            # Check for generic patterns
            if len(pattern_text.split()) <= 2:
                return "simple"
            elif len(pattern_text.split()) <= 5:
                return "moderate"
            else:
                return "complex"

        except Exception as e:
            logger.error(f"Error determining pattern type: {e}")
            return "unknown"

    def analyze_pattern_performance(
        self, patterns: List[QueryPattern]
    ) -> Dict[str, Any]:
        """
        Analyze performance of query patterns.

        Args:
            patterns: List of QueryPattern objects

        Returns:
            Performance analysis results
        """
        try:
            if not patterns:
                return {
                    "total_patterns": 0,
                    "avg_success_rate": 0.0,
                    "avg_relevance_score": 0.0,
                    "avg_response_time": 0.0,
                    "pattern_types": {},
                    "top_performing_patterns": [],
                    "problematic_patterns": [],
                }

            # Calculate overall metrics
            total_patterns = len(patterns)
            avg_success_rate = statistics.mean([p.success_rate for p in patterns])
            avg_relevance_score = statistics.mean(
                [p.avg_relevance_score for p in patterns]
            )
            avg_response_time = statistics.mean([p.avg_response_time for p in patterns])

            # Analyze pattern types
            pattern_types = {}
            for pattern in patterns:
                pattern_type = pattern.pattern_type
                if pattern_type not in pattern_types:
                    pattern_types[pattern_type] = {
                        "count": 0,
                        "avg_success_rate": 0.0,
                        "avg_relevance_score": 0.0,
                    }

                pattern_types[pattern_type]["count"] += 1
                pattern_types[pattern_type]["avg_success_rate"] += pattern.success_rate
                pattern_types[pattern_type][
                    "avg_relevance_score"
                ] += pattern.avg_relevance_score

            # Calculate averages for pattern types
            for pattern_type in pattern_types:
                count = pattern_types[pattern_type]["count"]
                pattern_types[pattern_type]["avg_success_rate"] /= count
                pattern_types[pattern_type]["avg_relevance_score"] /= count

            # Identify top performing patterns
            top_performing_patterns = sorted(
                patterns, key=lambda x: x.success_rate, reverse=True
            )[:5]

            # Identify problematic patterns
            problematic_patterns = [
                p
                for p in patterns
                if p.success_rate < 0.5 or p.avg_relevance_score < 0.5
            ][:5]

            return {
                "total_patterns": total_patterns,
                "avg_success_rate": avg_success_rate,
                "avg_relevance_score": avg_relevance_score,
                "avg_response_time": avg_response_time,
                "pattern_types": pattern_types,
                "top_performing_patterns": [
                    {
                        "pattern_text": p.pattern_text,
                        "pattern_type": p.pattern_type,
                        "success_rate": p.success_rate,
                        "avg_relevance_score": p.avg_relevance_score,
                    }
                    for p in top_performing_patterns
                ],
                "problematic_patterns": [
                    {
                        "pattern_text": p.pattern_text,
                        "pattern_type": p.pattern_type,
                        "success_rate": p.success_rate,
                        "avg_relevance_score": p.avg_relevance_score,
                    }
                    for p in problematic_patterns
                ],
            }

        except Exception as e:
            logger.error(f"Error analyzing pattern performance: {e}")
            return {
                "total_patterns": 0,
                "avg_success_rate": 0.0,
                "avg_relevance_score": 0.0,
                "avg_response_time": 0.0,
                "pattern_types": {},
                "top_performing_patterns": [],
                "problematic_patterns": [],
            }

    # Transfer Pattern Extraction Methods

    def extract_transferable_patterns(
        self, store_profiles: List[Any], source_store_id: str
    ) -> List[TransferablePattern]:
        """
        Extract transferable patterns from store profiles.

        Args:
            store_profiles: List of store profiles
            source_store_id: Source store ID

        Returns:
            List of TransferablePattern objects
        """
        try:
            transferable_patterns = []

            for profile in store_profiles:
                if profile.store_id == source_store_id:
                    continue

                # Extract patterns from successful query patterns
                for pattern_text in profile.successful_query_patterns:
                    pattern = self._create_transferable_pattern(
                        pattern_text, profile, source_store_id
                    )
                    if pattern:
                        transferable_patterns.append(pattern)

                # Extract patterns from recommended improvements
                for improvement in profile.recommended_improvements:
                    pattern = self._create_transferable_pattern(
                        improvement,
                        profile,
                        source_store_id,
                        pattern_type="improvement",
                    )
                    if pattern:
                        transferable_patterns.append(pattern)

            # Sort by transfer potential
            transferable_patterns.sort(key=lambda x: x.transfer_potential, reverse=True)

            logger.info(
                f"Extracted {len(transferable_patterns)} transferable patterns from {source_store_id}"
            )
            return transferable_patterns

        except Exception as e:
            logger.error(f"Error extracting transferable patterns: {e}")
            return []

    def _create_transferable_pattern(
        self,
        pattern_text: str,
        profile: Any,
        source_store_id: str,
        pattern_type: str = "query",
    ) -> Optional[TransferablePattern]:
        """
        Create a TransferablePattern object.

        Args:
            pattern_text: Pattern text
            profile: Store profile
            source_store_id: Source store ID
            pattern_type: Type of pattern

        Returns:
            TransferablePattern object or None
        """
        try:
            # Calculate transfer potential
            transfer_potential = self._calculate_transfer_potential(
                pattern_text, profile
            )

            # Calculate confidence score
            confidence_score = self._calculate_pattern_confidence(pattern_text, profile)

            # Determine pattern type
            if pattern_type == "improvement":
                final_pattern_type = "improvement"
            else:
                final_pattern_type = self._determine_pattern_type(
                    pattern_text, pd.DataFrame()
                )

            return TransferablePattern(
                pattern_type=final_pattern_type,
                pattern_text=pattern_text,
                source_store_id=source_store_id,
                success_rate=profile.avg_relevance_score_baseline,
                avg_relevance_score=profile.avg_relevance_score_baseline,
                transfer_potential=transfer_potential,
                confidence_score=confidence_score,
                usage_count=len(profile.successful_query_patterns),
                last_updated=datetime.now(),
            )

        except Exception as e:
            logger.error(f"Error creating transferable pattern: {e}")
            return None

    def _calculate_transfer_potential(self, pattern_text: str, profile: Any) -> float:
        """
        Calculate transfer potential for a pattern.

        Args:
            pattern_text: Pattern text
            profile: Store profile

        Returns:
            Transfer potential score between 0.0 and 1.0
        """
        try:
            potential_factors = []

            # Success rate factor
            if hasattr(profile, "avg_relevance_score_baseline"):
                potential_factors.append(profile.avg_relevance_score_baseline)

            # Performance factor
            if hasattr(profile, "avg_response_time_baseline"):
                response_time_factor = 1.0 / (1.0 + profile.avg_response_time_baseline)
                potential_factors.append(response_time_factor)

            # Diversity factor
            if hasattr(profile, "avg_diversity_score"):
                potential_factors.append(profile.avg_diversity_score)

            # Price coherence factor
            if hasattr(profile, "avg_price_coherence"):
                potential_factors.append(profile.avg_price_coherence)

            # Pattern complexity factor (simpler patterns are more transferable)
            complexity = len(pattern_text.split()) / 10.0
            complexity_factor = 1.0 - min(complexity, 1.0)
            potential_factors.append(complexity_factor)

            return statistics.mean(potential_factors) if potential_factors else 0.5

        except Exception as e:
            logger.error(f"Error calculating transfer potential: {e}")
            return 0.5

    def _calculate_pattern_confidence(self, pattern_text: str, profile: Any) -> float:
        """
        Calculate confidence score for a pattern.

        Args:
            pattern_text: Pattern text
            profile: Store profile

        Returns:
            Confidence score between 0.0 and 1.0
        """
        try:
            confidence_factors = []

            # Usage count factor
            if hasattr(profile, "successful_query_patterns"):
                usage_count = len(profile.successful_query_patterns)
                usage_factor = min(usage_count / 10.0, 1.0)
                confidence_factors.append(usage_factor)

            # Performance factor
            if hasattr(profile, "avg_relevance_score_baseline"):
                performance_factor = profile.avg_relevance_score_baseline
                confidence_factors.append(performance_factor)

            # Pattern stability factor (longer patterns are more stable)
            stability_factor = min(len(pattern_text) / 50.0, 1.0)
            confidence_factors.append(stability_factor)

            return statistics.mean(confidence_factors) if confidence_factors else 0.5

        except Exception as e:
            logger.error(f"Error calculating pattern confidence: {e}")
            return 0.5

    # Combined Analysis Methods

    def get_pattern_recommendations(self, patterns: List[QueryPattern]) -> List[str]:
        """
        Get recommendations based on pattern analysis.

        Args:
            patterns: List of QueryPattern objects

        Returns:
            List of recommendations
        """
        try:
            recommendations = []

            if not patterns:
                return ["Monitor query patterns regularly"]

            # Analyze success rates
            success_rates = [p.success_rate for p in patterns]
            avg_success_rate = statistics.mean(success_rates)

            if avg_success_rate < 0.7:
                recommendations.append(
                    "Improve query pattern success rates through better matching"
                )

            # Analyze response times
            response_times = [p.avg_response_time for p in patterns]
            avg_response_time = statistics.mean(response_times)

            if avg_response_time > 2.0:
                recommendations.append("Optimize response times for query patterns")

            # Analyze complexity
            complex_patterns = [p for p in patterns if p.complexity_score > 0.7]
            if len(complex_patterns) > len(patterns) * 0.3:
                recommendations.append("Consider simplifying complex query patterns")

            # Analyze pattern types
            pattern_types = {}
            for pattern in patterns:
                pattern_type = pattern.pattern_type
                if pattern_type not in pattern_types:
                    pattern_types[pattern_type] = []
                pattern_types[pattern_type].append(pattern.success_rate)

            # Check for underperforming pattern types
            for pattern_type, success_rates in pattern_types.items():
                avg_type_success = statistics.mean(success_rates)
                if avg_type_success < 0.6:
                    recommendations.append(
                        f"Improve {pattern_type} pattern performance"
                    )

            # Add general recommendations
            if len(recommendations) == 0:
                recommendations.append("Monitor pattern performance regularly")
                recommendations.append("Implement A/B testing for query patterns")

            return recommendations

        except Exception as e:
            logger.error(f"Error getting pattern recommendations: {e}")
            return ["Monitor query patterns regularly"]

    def analyze_transfer_potential(
        self, transferable_patterns: List[TransferablePattern]
    ) -> Dict[str, Any]:
        """
        Analyze transfer potential of patterns.

        Args:
            transferable_patterns: List of TransferablePattern objects

        Returns:
            Transfer potential analysis
        """
        try:
            if not transferable_patterns:
                return {
                    "total_patterns": 0,
                    "avg_transfer_potential": 0.0,
                    "avg_confidence": 0.0,
                    "pattern_types": {},
                    "top_transferable_patterns": [],
                    "low_potential_patterns": [],
                }

            # Calculate overall metrics
            total_patterns = len(transferable_patterns)
            avg_transfer_potential = statistics.mean(
                [p.transfer_potential for p in transferable_patterns]
            )
            avg_confidence = statistics.mean(
                [p.confidence_score for p in transferable_patterns]
            )

            # Analyze pattern types
            pattern_types = {}
            for pattern in transferable_patterns:
                pattern_type = pattern.pattern_type
                if pattern_type not in pattern_types:
                    pattern_types[pattern_type] = {
                        "count": 0,
                        "avg_transfer_potential": 0.0,
                        "avg_confidence": 0.0,
                    }

                pattern_types[pattern_type]["count"] += 1
                pattern_types[pattern_type][
                    "avg_transfer_potential"
                ] += pattern.transfer_potential
                pattern_types[pattern_type][
                    "avg_confidence"
                ] += pattern.confidence_score

            # Calculate averages for pattern types
            for pattern_type in pattern_types:
                count = pattern_types[pattern_type]["count"]
                pattern_types[pattern_type]["avg_transfer_potential"] /= count
                pattern_types[pattern_type]["avg_confidence"] /= count

            # Identify top transferable patterns
            top_transferable_patterns = sorted(
                transferable_patterns, key=lambda x: x.transfer_potential, reverse=True
            )[:5]

            # Identify low potential patterns
            low_potential_patterns = [
                p
                for p in transferable_patterns
                if p.transfer_potential < 0.3 or p.confidence_score < 0.3
            ][:5]

            return {
                "total_patterns": total_patterns,
                "avg_transfer_potential": avg_transfer_potential,
                "avg_confidence": avg_confidence,
                "pattern_types": pattern_types,
                "top_transferable_patterns": [
                    {
                        "pattern_text": p.pattern_text,
                        "pattern_type": p.pattern_type,
                        "transfer_potential": p.transfer_potential,
                        "confidence_score": p.confidence_score,
                    }
                    for p in top_transferable_patterns
                ],
                "low_potential_patterns": [
                    {
                        "pattern_text": p.pattern_text,
                        "pattern_type": p.pattern_type,
                        "transfer_potential": p.transfer_potential,
                        "confidence_score": p.confidence_score,
                    }
                    for p in low_potential_patterns
                ],
            }

        except Exception as e:
            logger.error(f"Error analyzing transfer potential: {e}")
            return {
                "total_patterns": 0,
                "avg_transfer_potential": 0.0,
                "avg_confidence": 0.0,
                "pattern_types": {},
                "top_transferable_patterns": [],
                "low_potential_patterns": [],
            }
