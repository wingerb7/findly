#!/usr/bin/env python3
"""
Automatic Relevance Scorer Module

This module provides automatic relevance scoring functionality for benchmark operations.
Extracted from enhanced_benchmark_search.py for better modularity.
"""

import logging
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Constants
DEFAULT_PRICE_COHERENCE_THRESHOLD = 0.7
DEFAULT_DIVERSITY_THRESHOLD = 0.5
DEFAULT_CATEGORY_RELEVANCE_THRESHOLD = 0.6


@dataclass
class RelevanceScore:
    """Relevance score for search results."""

    semantic_relevance: float
    contextual_relevance: float
    user_intent_alignment: float
    overall_relevance: float


class AutomaticRelevanceScorer:
    """
    Automatically scores the relevance of search results.

    Provides comprehensive relevance scoring for benchmark operations.
    """

    def __init__(self):
        """Initialize the automatic relevance scorer."""
        logger.info("Initialized AutomaticRelevanceScorer")

    def calculate_semantic_relevance(
        self, results: List[Any], query_analysis: Any
    ) -> float:
        """
        Calculate semantic relevance of search results.

        Args:
            results: List of search results
            query_analysis: QueryAnalysis object

        Returns:
            Semantic relevance score between 0.0 and 1.0
        """
        if not results:
            return 0.0

        total_relevance = 0.0
        valid_results = 0

        for result in results:
            if hasattr(result, "similarity"):
                # Use similarity score as base semantic relevance
                relevance = min(result.similarity, 1.0)
                total_relevance += relevance
                valid_results += 1

        if valid_results == 0:
            return 0.0

        avg_relevance = total_relevance / valid_results

        # Boost relevance based on query complexity
        if hasattr(query_analysis, "complexity_score"):
            complexity_boost = min(query_analysis.complexity_score * 0.2, 0.2)
            avg_relevance = min(avg_relevance + complexity_boost, 1.0)

        logger.debug(f"Calculated semantic relevance: {avg_relevance:.2f}")
        return round(avg_relevance, 2)

    def calculate_contextual_relevance(
        self, results: List[Any], query_analysis: Any
    ) -> float:
        """
        Calculate contextual relevance of search results.

        Args:
            results: List of search results
            query_analysis: QueryAnalysis object

        Returns:
            Contextual relevance score between 0.0 and 1.0
        """
        if not results:
            return 0.0

        contextual_scores = []

        for result in results:
            score = 0.0

            # Check for intent alignment
            if hasattr(query_analysis, "detected_intents"):
                for intent_type, matches in query_analysis.detected_intents.items():
                    if self._check_intent_alignment(result, intent_type, matches):
                        score += 0.3

            # Check for price coherence
            if hasattr(result, "price"):
                price_coherence = self._calculate_price_coherence(
                    [r.price for r in results], query_analysis
                )
                score += price_coherence * 0.3

            # Check for category relevance
            category_relevance = self._calculate_category_relevance(
                results, query_analysis
            )
            score += category_relevance * 0.4

            contextual_scores.append(min(score, 1.0))

        if not contextual_scores:
            return 0.0

        avg_contextual_relevance = sum(contextual_scores) / len(contextual_scores)

        logger.debug(f"Calculated contextual relevance: {avg_contextual_relevance:.2f}")
        return round(avg_contextual_relevance, 2)

    def calculate_user_intent_alignment(
        self, results: List[Any], query_analysis: Any
    ) -> float:
        """
        Calculate how well results align with user intent.

        Args:
            results: List of search results
            query_analysis: QueryAnalysis object

        Returns:
            User intent alignment score between 0.0 and 1.0
        """
        if not results or not hasattr(query_analysis, "detected_intents"):
            return 0.0

        alignment_scores = []

        for result in results:
            score = 0.0

            # Check each detected intent
            for intent_type, matches in query_analysis.detected_intents.items():
                intent_score = self._calculate_intent_alignment_score(
                    result, intent_type, matches
                )
                score += intent_score

            # Normalize by number of intents
            if query_analysis.detected_intents:
                score = score / len(query_analysis.detected_intents)

            alignment_scores.append(min(score, 1.0))

        if not alignment_scores:
            return 0.0

        avg_alignment = sum(alignment_scores) / len(alignment_scores)

        logger.debug(f"Calculated user intent alignment: {avg_alignment:.2f}")
        return round(avg_alignment, 2)

    def _check_intent_alignment(
        self, result: Any, intent_type: str, matches: List[str]
    ) -> bool:
        """
        Check if a result aligns with a specific intent.

        Args:
            result: Search result
            intent_type: Type of intent
            matches: Intent matches

        Returns:
            True if aligned, False otherwise
        """
        if not hasattr(result, "tags"):
            return False

        result_tags = result.tags if result.tags else []
        result_text = " ".join(result_tags).lower()

        # Check if any intent matches are in the result
        for match in matches:
            if match.lower() in result_text:
                return True

        return False

    def _calculate_price_coherence(
        self, prices: List[float], query_analysis: Any
    ) -> float:
        """
        Calculate price coherence based on query intent.

        Args:
            prices: List of prices
            query_analysis: QueryAnalysis object

        Returns:
            Price coherence score between 0.0 and 1.0
        """
        if not prices:
            return 0.0

        # Check for price intent
        if (
            hasattr(query_analysis, "detected_intents")
            and "price_intent" in query_analysis.detected_intents
        ):
            price_matches = query_analysis.detected_intents["price_intent"]

            # Calculate price range
            min_price = min(prices)
            max_price = max(prices)
            price_range = max_price - min_price

            # Check for "goedkoop" or "duur" intent
            for match in price_matches:
                if "goedkoop" in match.lower() or "cheap" in match.lower():
                    # Prefer lower prices
                    avg_price = sum(prices) / len(prices)
                    if avg_price < 50:  # Arbitrary threshold
                        return 0.8
                    else:
                        return 0.3
                elif "duur" in match.lower() or "expensive" in match.lower():
                    # Prefer higher prices
                    avg_price = sum(prices) / len(prices)
                    if avg_price > 100:  # Arbitrary threshold
                        return 0.8
                    else:
                        return 0.3

        # Default coherence based on price range consistency
        if len(prices) > 1:
            # Calculate coefficient of variation
            mean_price = sum(prices) / len(prices)
            variance = sum((p - mean_price) ** 2 for p in prices) / len(prices)
            std_dev = variance**0.5

            if mean_price > 0:
                cv = std_dev / mean_price
                # Lower CV means more coherent prices
                coherence = max(0.0, 1.0 - cv)
                return round(coherence, 2)

        return 0.5  # Default coherence

    def _calculate_category_relevance(
        self, results: List[Any], query_analysis: Any
    ) -> float:
        """
        Calculate category relevance of results.

        Args:
            results: List of search results
            query_analysis: QueryAnalysis object

        Returns:
            Category relevance score between 0.0 and 1.0
        """
        if not results:
            return 0.0

        # Extract categories from results
        categories = []
        for result in results:
            if hasattr(result, "tags") and result.tags:
                # Look for category-like tags
                for tag in result.tags:
                    if any(
                        cat_word in tag.lower()
                        for cat_word in ["category", "type", "style"]
                    ):
                        categories.append(tag.lower())

        if not categories:
            return 0.5  # Default relevance

        # Check for category diversity
        unique_categories = set(categories)
        diversity_score = (
            len(unique_categories) / len(categories) if categories else 0.0
        )

        # Boost relevance if categories align with query
        if hasattr(query_analysis, "detected_intents"):
            for intent_type, matches in query_analysis.detected_intents.items():
                for match in matches:
                    if any(match.lower() in cat for cat in categories):
                        diversity_score = min(diversity_score + 0.3, 1.0)

        return round(diversity_score, 2)

    def _calculate_intent_alignment_score(
        self, result: Any, intent_type: str, matches: List[str]
    ) -> float:
        """
        Calculate alignment score for a specific intent.

        Args:
            result: Search result
            intent_type: Type of intent
            matches: Intent matches

        Returns:
            Alignment score between 0.0 and 1.0
        """
        if not hasattr(result, "tags"):
            return 0.0

        result_tags = result.tags if result.tags else []
        result_text = " ".join(result_tags).lower()

        alignment_score = 0.0

        for match in matches:
            match_lower = match.lower()

            # Exact match
            if match_lower in result_text:
                alignment_score += 0.5
            # Partial match
            elif any(word in result_text for word in match_lower.split()):
                alignment_score += 0.3
            # Related terms
            elif self._check_related_terms(match_lower, result_text, intent_type):
                alignment_score += 0.2

        return min(alignment_score, 1.0)

    def _check_related_terms(
        self, match: str, result_text: str, intent_type: str
    ) -> bool:
        """
        Check for related terms based on intent type.

        Args:
            match: Intent match
            result_text: Result text
            intent_type: Type of intent

        Returns:
            True if related terms found, False otherwise
        """
        related_terms = {
            "price_intent": {
                "goedkoop": ["budget", "affordable", "economical"],
                "duur": ["premium", "luxury", "exclusive"],
                "korting": ["discount", "sale", "offer"],
            },
            "color_intent": {
                "zwart": ["black", "dark", "ebony"],
                "rood": ["red", "crimson", "scarlet"],
                "blauw": ["blue", "navy", "azure"],
            },
            "size_intent": {
                "groot": ["large", "big", "oversized"],
                "klein": ["small", "tiny", "mini"],
                "medium": ["medium", "average", "standard"],
            },
        }

        if intent_type in related_terms and match in related_terms[intent_type]:
            related = related_terms[intent_type][match]
            return any(term in result_text for term in related)

        return False

    def calculate_overall_relevance(
        self,
        semantic_relevance: float,
        contextual_relevance: float,
        user_intent_alignment: float,
    ) -> float:
        """
        Calculate overall relevance score.

        Args:
            semantic_relevance: Semantic relevance score
            contextual_relevance: Contextual relevance score
            user_intent_alignment: User intent alignment score

        Returns:
            Overall relevance score between 0.0 and 1.0
        """
        # Weighted combination of all relevance scores
        overall_relevance = (
            semantic_relevance * 0.4
            + contextual_relevance * 0.3
            + user_intent_alignment * 0.3
        )

        return round(overall_relevance, 2)

    def get_relevance_summary(
        self, results: List[Any], query_analysis: Any
    ) -> Dict[str, Any]:
        """
        Get a comprehensive relevance summary.

        Args:
            results: List of search results
            query_analysis: QueryAnalysis object

        Returns:
            Dictionary with relevance summary
        """
        semantic_relevance = self.calculate_semantic_relevance(results, query_analysis)
        contextual_relevance = self.calculate_contextual_relevance(
            results, query_analysis
        )
        user_intent_alignment = self.calculate_user_intent_alignment(
            results, query_analysis
        )
        overall_relevance = self.calculate_overall_relevance(
            semantic_relevance, contextual_relevance, user_intent_alignment
        )

        return {
            "semantic_relevance": semantic_relevance,
            "contextual_relevance": contextual_relevance,
            "user_intent_alignment": user_intent_alignment,
            "overall_relevance": overall_relevance,
            "result_count": len(results),
            "relevance_breakdown": {
                "semantic_weight": 0.4,
                "contextual_weight": 0.3,
                "intent_weight": 0.3,
            },
        }
