#!/usr/bin/env python3
"""
Refinement Behavior Module

This module provides user behavior analysis functionality.
Extracted from refinement_agent.py for better modularity.
"""

import logging
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Constants
BEHAVIOR_WEIGHTS = {
    "price_sensitive": 0.8,
    "brand_conscious": 0.6,
    "style_focused": 0.7,
    "budget_conscious": 0.9,
}

DEFAULT_BEHAVIOR_THRESHOLD = 0.5


@dataclass
class UserBehavior:
    """Represents user behavior patterns."""

    price_sensitive: float = 0.0
    brand_conscious: float = 0.0
    style_focused: float = 0.0
    budget_conscious: float = 0.0
    search_frequency: float = 0.0
    conversion_rate: float = 0.0
    avg_session_duration: float = 0.0


class RefinementBehaviorAnalyzer:
    """
    Analyzer for user behavior patterns.

    Provides comprehensive analysis of user behavior for refinement generation.
    """

    def __init__(self):
        """Initialize the refinement behavior analyzer."""
        self.behavior_weights = BEHAVIOR_WEIGHTS.copy()
        logger.info("Initialized RefinementBehaviorAnalyzer")

    def analyze_user_behavior(self, context: Any) -> Dict[str, float]:
        """
        Analyze user behavior from context.

        Args:
            context: RefinementContext object

        Returns:
            Dictionary with behavior scores
        """
        try:
            behavior_scores = {}

            # Analyze price sensitivity
            behavior_scores["price_sensitive"] = self._analyze_price_sensitivity(
                context
            )

            # Analyze brand consciousness
            behavior_scores["brand_conscious"] = self._analyze_brand_consciousness(
                context
            )

            # Analyze style focus
            behavior_scores["style_focused"] = self._analyze_style_focus(context)

            # Analyze budget consciousness
            behavior_scores["budget_conscious"] = self._analyze_budget_consciousness(
                context
            )

            logger.debug(f"Analyzed user behavior: {behavior_scores}")
            return behavior_scores

        except Exception as e:
            logger.error(f"Failed to analyze user behavior: {e}")
            return {
                "price_sensitive": 0.0,
                "brand_conscious": 0.0,
                "style_focused": 0.0,
                "budget_conscious": 0.0,
            }

    def _analyze_price_sensitivity(self, context: Any) -> float:
        """
        Analyze price sensitivity from context.

        Args:
            context: RefinementContext object

        Returns:
            Price sensitivity score between 0.0 and 1.0
        """
        try:
            score = 0.0

            # Check for price-related terms in search query
            query_lower = context.search_query.lower()
            price_terms = [
                "cheap",
                "affordable",
                "budget",
                "price",
                "cost",
                "expensive",
                "luxury",
            ]

            for term in price_terms:
                if term in query_lower:
                    score += 0.3

            # Check price range
            if hasattr(context, "price_range") and context.price_range:
                min_price = context.price_range.get("min", 0)
                max_price = context.price_range.get("max", float("inf"))

                # Lower price range indicates higher price sensitivity
                if max_price < 100:
                    score += 0.4
                elif max_price < 500:
                    score += 0.2
                else:
                    score += 0.1

            # Check average price
            if hasattr(context, "avg_price") and context.avg_price:
                if context.avg_price < 50:
                    score += 0.3
                elif context.avg_price < 200:
                    score += 0.2
                else:
                    score += 0.1

            # Normalize score
            return min(score, 1.0)

        except Exception as e:
            logger.error(f"Failed to analyze price sensitivity: {e}")
            return 0.0

    def _analyze_brand_consciousness(self, context: Any) -> float:
        """
        Analyze brand consciousness from context.

        Args:
            context: RefinementContext object

        Returns:
            Brand consciousness score between 0.0 and 1.0
        """
        try:
            score = 0.0

            # Check for brand-related terms in search query
            query_lower = context.search_query.lower()
            brand_terms = [
                "brand",
                "designer",
                "luxury",
                "premium",
                "nike",
                "adidas",
                "gucci",
            ]

            for term in brand_terms:
                if term in query_lower:
                    score += 0.4

            # Check for brands in context
            if hasattr(context, "brands") and context.brands:
                if len(context.brands) > 0:
                    score += 0.3

                # Check for luxury brands
                luxury_brands = ["gucci", "prada", "louis vuitton", "hermes", "chanel"]
                for brand in context.brands:
                    if brand.lower() in luxury_brands:
                        score += 0.3

            # Normalize score
            return min(score, 1.0)

        except Exception as e:
            logger.error(f"Failed to analyze brand consciousness: {e}")
            return 0.0

    def _analyze_style_focus(self, context: Any) -> float:
        """
        Analyze style focus from context.

        Args:
            context: RefinementContext object

        Returns:
            Style focus score between 0.0 and 1.0
        """
        try:
            score = 0.0

            # Check for style-related terms in search query
            query_lower = context.search_query.lower()
            style_terms = [
                "style",
                "fashion",
                "trendy",
                "modern",
                "classic",
                "casual",
                "formal",
            ]

            for term in style_terms:
                if term in query_lower:
                    score += 0.3

            # Check for categories that indicate style focus
            if hasattr(context, "categories") and context.categories:
                style_categories = ["clothing", "fashion", "accessories", "shoes"]
                for category in context.categories:
                    if category.lower() in style_categories:
                        score += 0.2

            # Check for colors (indicates style awareness)
            if hasattr(context, "colors") and context.colors:
                if len(context.colors) > 0:
                    score += 0.2

            # Check for materials (indicates style awareness)
            if hasattr(context, "materials") and context.materials:
                if len(context.materials) > 0:
                    score += 0.2

            # Normalize score
            return min(score, 1.0)

        except Exception as e:
            logger.error(f"Failed to analyze style focus: {e}")
            return 0.0

    def _analyze_budget_consciousness(self, context: Any) -> float:
        """
        Analyze budget consciousness from context.

        Args:
            context: RefinementContext object

        Returns:
            Budget consciousness score between 0.0 and 1.0
        """
        try:
            score = 0.0

            # Check for budget-related terms in search query
            query_lower = context.search_query.lower()
            budget_terms = ["budget", "economical", "value", "deal", "discount", "sale"]

            for term in budget_terms:
                if term in query_lower:
                    score += 0.4

            # Check price range (lower prices indicate budget consciousness)
            if hasattr(context, "price_range") and context.price_range:
                max_price = context.price_range.get("max", float("inf"))

                if max_price < 50:
                    score += 0.4
                elif max_price < 200:
                    score += 0.3
                elif max_price < 500:
                    score += 0.2
                else:
                    score += 0.1

            # Check average price
            if hasattr(context, "avg_price") and context.avg_price:
                if context.avg_price < 30:
                    score += 0.3
                elif context.avg_price < 100:
                    score += 0.2
                else:
                    score += 0.1

            # Normalize score
            return min(score, 1.0)

        except Exception as e:
            logger.error(f"Failed to analyze budget consciousness: {e}")
            return 0.0

    def is_price_sensitive(self, behavior: Dict[str, float]) -> bool:
        """
        Check if user is price sensitive.

        Args:
            behavior: Behavior scores dictionary

        Returns:
            True if price sensitive, False otherwise
        """
        try:
            price_sensitive_score = behavior.get("price_sensitive", 0.0)
            budget_conscious_score = behavior.get("budget_conscious", 0.0)

            # Combine scores with weights
            combined_score = (
                price_sensitive_score
                * self.behavior_weights.get("price_sensitive", 0.8)
                + budget_conscious_score
                * self.behavior_weights.get("budget_conscious", 0.9)
            ) / 2

            return combined_score > DEFAULT_BEHAVIOR_THRESHOLD

        except Exception as e:
            logger.error(f"Failed to check price sensitivity: {e}")
            return False

    def is_brand_conscious(self, behavior: Dict[str, float]) -> bool:
        """
        Check if user is brand conscious.

        Args:
            behavior: Behavior scores dictionary

        Returns:
            True if brand conscious, False otherwise
        """
        try:
            brand_conscious_score = behavior.get("brand_conscious", 0.0)
            return brand_conscious_score > DEFAULT_BEHAVIOR_THRESHOLD

        except Exception as e:
            logger.error(f"Failed to check brand consciousness: {e}")
            return False

    def is_style_focused(self, behavior: Dict[str, float]) -> bool:
        """
        Check if user is style focused.

        Args:
            behavior: Behavior scores dictionary

        Returns:
            True if style focused, False otherwise
        """
        try:
            style_focused_score = behavior.get("style_focused", 0.0)
            return style_focused_score > DEFAULT_BEHAVIOR_THRESHOLD

        except Exception as e:
            logger.error(f"Failed to check style focus: {e}")
            return False

    def get_primary_behavior(self, behavior: Dict[str, float]) -> str:
        """
        Get the primary behavior pattern.

        Args:
            behavior: Behavior scores dictionary

        Returns:
            Primary behavior pattern name
        """
        try:
            if not behavior:
                return "general"

            # Find the highest scoring behavior
            max_score = 0.0
            primary_behavior = "general"

            for behavior_name, score in behavior.items():
                if score > max_score:
                    max_score = score
                    primary_behavior = behavior_name

            return primary_behavior

        except Exception as e:
            logger.error(f"Failed to get primary behavior: {e}")
            return "general"

    def get_behavior_summary(self, behavior: Dict[str, float]) -> Dict[str, Any]:
        """
        Get a summary of user behavior.

        Args:
            behavior: Behavior scores dictionary

        Returns:
            Dictionary with behavior summary
        """
        try:
            summary = {
                "primary_behavior": self.get_primary_behavior(behavior),
                "behavior_scores": behavior.copy(),
                "behavior_indicators": {},
            }

            # Add behavior indicators
            summary["behavior_indicators"] = {
                "price_sensitive": self.is_price_sensitive(behavior),
                "brand_conscious": self.is_brand_conscious(behavior),
                "style_focused": self.is_style_focused(behavior),
                "budget_conscious": behavior.get("budget_conscious", 0.0)
                > DEFAULT_BEHAVIOR_THRESHOLD,
            }

            return summary

        except Exception as e:
            logger.error(f"Failed to get behavior summary: {e}")
            return {
                "primary_behavior": "general",
                "behavior_scores": {},
                "behavior_indicators": {},
            }
