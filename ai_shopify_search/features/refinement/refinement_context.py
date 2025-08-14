#!/usr/bin/env python3
"""
Refinement Context Module

This module provides context analysis and scoring functionality.
Extracted from refinement_agent.py for better modularity.
"""

import logging
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Constants
DEFAULT_CONTEXT_SCORE_WEIGHTS = {
    "query_complexity": 0.3,
    "result_count": 0.2,
    "price_range": 0.2,
    "category_diversity": 0.15,
    "brand_diversity": 0.15,
}


@dataclass
class ContextScore:
    """Represents a context score."""

    overall_score: float
    query_complexity: float
    result_count: float
    price_range: float
    category_diversity: float
    brand_diversity: float
    confidence: float


class RefinementContextAnalyzer:
    """
    Analyzer for refinement context.

    Provides comprehensive analysis of context for refinement generation.
    """

    def __init__(self):
        """Initialize the refinement context analyzer."""
        self.score_weights = DEFAULT_CONTEXT_SCORE_WEIGHTS.copy()
        logger.info("Initialized RefinementContextAnalyzer")

    def analyze_context(self, context: Any) -> ContextScore:
        """
        Analyze context for refinement generation.

        Args:
            context: RefinementContext object

        Returns:
            ContextScore object
        """
        try:
            # Calculate individual scores
            query_complexity = self._calculate_query_complexity(context)
            result_count = self._calculate_result_count_score(context)
            price_range = self._calculate_price_range_score(context)
            category_diversity = self._calculate_category_diversity_score(context)
            brand_diversity = self._calculate_brand_diversity_score(context)

            # Calculate overall score
            overall_score = (
                query_complexity * self.score_weights["query_complexity"]
                + result_count * self.score_weights["result_count"]
                + price_range * self.score_weights["price_range"]
                + category_diversity * self.score_weights["category_diversity"]
                + brand_diversity * self.score_weights["brand_diversity"]
            )

            # Calculate confidence
            confidence = self._calculate_confidence(context)

            context_score = ContextScore(
                overall_score=overall_score,
                query_complexity=query_complexity,
                result_count=result_count,
                price_range=price_range,
                category_diversity=category_diversity,
                brand_diversity=brand_diversity,
                confidence=confidence,
            )

            logger.debug(
                f"Analyzed context: overall_score={overall_score:.3f}, confidence={confidence:.3f}"
            )
            return context_score

        except Exception as e:
            logger.error(f"Failed to analyze context: {e}")
            return ContextScore(
                overall_score=0.0,
                query_complexity=0.0,
                result_count=0.0,
                price_range=0.0,
                category_diversity=0.0,
                brand_diversity=0.0,
                confidence=0.0,
            )

    def _calculate_query_complexity(self, context: Any) -> float:
        """
        Calculate query complexity score.

        Args:
            context: RefinementContext object

        Returns:
            Query complexity score between 0.0 and 1.0
        """
        try:
            query = context.search_query.lower()

            # Count words
            word_count = len(query.split())

            # Check for complex terms
            complex_terms = [
                "and",
                "or",
                "not",
                "with",
                "without",
                "between",
                "from",
                "to",
            ]
            complex_term_count = sum(1 for term in complex_terms if term in query)

            # Check for specific attributes
            attribute_terms = ["color", "size", "brand", "price", "material", "style"]
            attribute_count = sum(1 for term in attribute_terms if term in query)

            # Calculate complexity score
            complexity_score = 0.0

            # Word count contribution
            if word_count <= 2:
                complexity_score += 0.2
            elif word_count <= 5:
                complexity_score += 0.5
            else:
                complexity_score += 0.8

            # Complex terms contribution
            complexity_score += min(complex_term_count * 0.2, 0.4)

            # Attribute terms contribution
            complexity_score += min(attribute_count * 0.15, 0.3)

            return min(complexity_score, 1.0)

        except Exception as e:
            logger.error(f"Failed to calculate query complexity: {e}")
            return 0.5

    def _calculate_result_count_score(self, context: Any) -> float:
        """
        Calculate result count score.

        Args:
            context: RefinementContext object

        Returns:
            Result count score between 0.0 and 1.0
        """
        try:
            result_count = context.result_count

            # Score based on result count
            if result_count == 0:
                return 0.0
            elif result_count <= 5:
                return 0.3
            elif result_count <= 20:
                return 0.6
            elif result_count <= 100:
                return 0.8
            else:
                return 1.0

        except Exception as e:
            logger.error(f"Failed to calculate result count score: {e}")
            return 0.5

    def _calculate_price_range_score(self, context: Any) -> float:
        """
        Calculate price range score.

        Args:
            context: RefinementContext object

        Returns:
            Price range score between 0.0 and 1.0
        """
        try:
            if not hasattr(context, "price_range") or not context.price_range:
                return 0.5

            min_price = context.price_range.get("min", 0)
            max_price = context.price_range.get("max", 0)

            if max_price == 0:
                return 0.5

            # Calculate price range
            price_range = max_price - min_price

            # Score based on price range
            if price_range <= 50:
                return 0.3
            elif price_range <= 200:
                return 0.6
            elif price_range <= 1000:
                return 0.8
            else:
                return 1.0

        except Exception as e:
            logger.error(f"Failed to calculate price range score: {e}")
            return 0.5

    def _calculate_category_diversity_score(self, context: Any) -> float:
        """
        Calculate category diversity score.

        Args:
            context: RefinementContext object

        Returns:
            Category diversity score between 0.0 and 1.0
        """
        try:
            if not hasattr(context, "categories") or not context.categories:
                return 0.5

            category_count = len(context.categories)

            # Score based on category count
            if category_count == 0:
                return 0.0
            elif category_count == 1:
                return 0.2
            elif category_count <= 3:
                return 0.5
            elif category_count <= 10:
                return 0.8
            else:
                return 1.0

        except Exception as e:
            logger.error(f"Failed to calculate category diversity score: {e}")
            return 0.5

    def _calculate_brand_diversity_score(self, context: Any) -> float:
        """
        Calculate brand diversity score.

        Args:
            context: RefinementContext object

        Returns:
            Brand diversity score between 0.0 and 1.0
        """
        try:
            if not hasattr(context, "brands") or not context.brands:
                return 0.5

            brand_count = len(context.brands)

            # Score based on brand count
            if brand_count == 0:
                return 0.0
            elif brand_count == 1:
                return 0.2
            elif brand_count <= 5:
                return 0.5
            elif brand_count <= 20:
                return 0.8
            else:
                return 1.0

        except Exception as e:
            logger.error(f"Failed to calculate brand diversity score: {e}")
            return 0.5

    def _calculate_confidence(self, context: Any) -> float:
        """
        Calculate confidence in context analysis.

        Args:
            context: RefinementContext object

        Returns:
            Confidence score between 0.0 and 1.0
        """
        try:
            confidence_factors = []

            # Query confidence
            if hasattr(context, "search_query") and context.search_query:
                confidence_factors.append(0.8)
            else:
                confidence_factors.append(0.2)

            # Result count confidence
            if hasattr(context, "result_count") and context.result_count is not None:
                confidence_factors.append(0.9)
            else:
                confidence_factors.append(0.3)

            # Price range confidence
            if hasattr(context, "price_range") and context.price_range:
                confidence_factors.append(0.8)
            else:
                confidence_factors.append(0.4)

            # Categories confidence
            if hasattr(context, "categories") and context.categories:
                confidence_factors.append(0.7)
            else:
                confidence_factors.append(0.3)

            # Brands confidence
            if hasattr(context, "brands") and context.brands:
                confidence_factors.append(0.7)
            else:
                confidence_factors.append(0.3)

            # Calculate average confidence
            if confidence_factors:
                return sum(confidence_factors) / len(confidence_factors)
            else:
                return 0.5

        except Exception as e:
            logger.error(f"Failed to calculate confidence: {e}")
            return 0.5

    def get_context_summary(self, context_score: ContextScore) -> Dict[str, Any]:
        """
        Get a summary of context analysis.

        Args:
            context_score: ContextScore object

        Returns:
            Dictionary with context summary
        """
        try:
            return {
                "overall_score": round(context_score.overall_score, 3),
                "query_complexity": round(context_score.query_complexity, 3),
                "result_count": round(context_score.result_count, 3),
                "price_range": round(context_score.price_range, 3),
                "category_diversity": round(context_score.category_diversity, 3),
                "brand_diversity": round(context_score.brand_diversity, 3),
                "confidence": round(context_score.confidence, 3),
                "score_level": self._get_score_level(context_score.overall_score),
            }

        except Exception as e:
            logger.error(f"Failed to get context summary: {e}")
            return {
                "overall_score": 0.0,
                "query_complexity": 0.0,
                "result_count": 0.0,
                "price_range": 0.0,
                "category_diversity": 0.0,
                "brand_diversity": 0.0,
                "confidence": 0.0,
                "score_level": "unknown",
            }

    def _get_score_level(self, score: float) -> str:
        """
        Get score level description.

        Args:
            score: Score value

        Returns:
            Score level description
        """
        if score >= 0.8:
            return "high"
        elif score >= 0.5:
            return "medium"
        else:
            return "low"

    def update_score_weights(self, new_weights: Dict[str, float]):
        """
        Update score weights.

        Args:
            new_weights: New score weights dictionary
        """
        try:
            self.score_weights.update(new_weights)
            logger.info(f"Updated score weights: {new_weights}")

        except Exception as e:
            logger.error(f"Failed to update score weights: {e}")

    def get_score_weights(self) -> Dict[str, float]:
        """
        Get current score weights.

        Returns:
            Dictionary of score weights
        """
        return self.score_weights.copy()
