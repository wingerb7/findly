#!/usr/bin/env python3
"""
Filter Strategies Module

This module provides filter strategy definitions and management.
"""

import logging
from typing import Any, Dict, List

from .adaptive_filter_types import FilterStrategy

logger = logging.getLogger(__name__)

# Constants
DEFAULT_SUCCESS_RATE = 0.8
DEFAULT_PRIORITY = 1

# Price thresholds
PRICE_THRESHOLDS = {"LOW": 50, "MEDIUM": 200, "HIGH": 1000}

# Score thresholds
SCORE_THRESHOLDS = {"POOR": 0.6, "FAIR": 0.7, "GOOD": 0.8}

# Result count thresholds
RESULT_COUNT_THRESHOLDS = {"LOW": 5, "MEDIUM": 8, "HIGH": 15}

# Category coverage thresholds
CATEGORY_COVERAGE_THRESHOLDS = {"LOW": 0.3, "MEDIUM": 0.5, "HIGH": 0.7}


class FilterStrategyManager:
    """
    Manager for filter strategies.

    Provides methods for creating, managing, and retrieving filter strategies.
    """

    def __init__(self):
        """Initialize the filter strategy manager."""
        self.strategies = self._initialize_strategies()
        logger.info(
            f"Initialized FilterStrategyManager with {len(self.strategies)} strategies"
        )

    def _create_price_strategies(self) -> List[FilterStrategy]:
        """
        Create price-based filter strategies.

        Returns:
            List of price-based strategies
        """
        return [
            FilterStrategy(
                name="price_broaden_low",
                trigger_conditions={
                    "avg_price_top5": {"min": 0, "max": PRICE_THRESHOLDS["LOW"]},
                    "result_count": {"min": 0, "max": RESULT_COUNT_THRESHOLDS["LOW"]},
                    "score": {"min": 0, "max": SCORE_THRESHOLDS["POOR"]},
                },
                filter_actions={
                    "price_range": {"min": 0, "max": 100},
                    "broaden_search": True,
                },
                priority=DEFAULT_PRIORITY,
                success_rate=DEFAULT_SUCCESS_RATE,
                usage_count=0,
            ),
            FilterStrategy(
                name="price_broaden_high",
                trigger_conditions={
                    "avg_price_top5": {
                        "min": PRICE_THRESHOLDS["MEDIUM"],
                        "max": PRICE_THRESHOLDS["HIGH"],
                    },
                    "result_count": {"min": 0, "max": RESULT_COUNT_THRESHOLDS["LOW"]},
                    "score": {"min": 0, "max": SCORE_THRESHOLDS["POOR"]},
                },
                filter_actions={
                    "price_range": {"min": 150, "max": 500},
                    "broaden_search": True,
                },
                priority=DEFAULT_PRIORITY,
                success_rate=0.75,
                usage_count=0,
            ),
        ]

    def _create_category_strategies(self) -> List[FilterStrategy]:
        """
        Create category-based filter strategies.

        Returns:
            List of category-based strategies
        """
        return [
            FilterStrategy(
                name="category_broaden",
                trigger_conditions={
                    "category_coverage": {
                        "min": 0,
                        "max": CATEGORY_COVERAGE_THRESHOLDS["LOW"],
                    },
                    "result_count": {
                        "min": 0,
                        "max": RESULT_COUNT_THRESHOLDS["MEDIUM"],
                    },
                    "score": {"min": 0, "max": SCORE_THRESHOLDS["FAIR"]},
                },
                filter_actions={
                    "category_expansion": True,
                    "include_related_categories": True,
                },
                priority=2,
                success_rate=0.7,
                usage_count=0,
            )
        ]

    def _create_diversity_strategies(self) -> List[FilterStrategy]:
        """
        Create diversity-based filter strategies.

        Returns:
            List of diversity-based strategies
        """
        return [
            FilterStrategy(
                name="diversity_improve",
                trigger_conditions={
                    "diversity_score": {"min": 0, "max": 0.4},
                    "result_count": {"min": 5, "max": 20},
                    "score": {"min": 0, "max": SCORE_THRESHOLDS["FAIR"]},
                },
                filter_actions={"force_diversity": True, "max_similar_items": 3},
                priority=3,
                success_rate=0.65,
                usage_count=0,
            )
        ]

    def _initialize_strategies(self) -> List[FilterStrategy]:
        """
        Initialize predefined filter strategies.

        Returns:
            List of filter strategies
        """
        strategies = []

        # Add price-based strategies
        strategies.extend(self._create_price_strategies())

        # Add category-based strategies
        strategies.extend(self._create_category_strategies())

        # Add diversity-based strategies
        strategies.extend(self._create_diversity_strategies())

        return strategies

    def get_strategies(self) -> List[FilterStrategy]:
        """
        Get all available strategies.

        Returns:
            List of all strategies
        """
        return self.strategies.copy()

    def get_strategy_by_name(self, name: str) -> FilterStrategy:
        """
        Get strategy by name.

        Args:
            name: Strategy name

        Returns:
            FilterStrategy or None if not found
        """
        for strategy in self.strategies:
            if strategy.name == name:
                return strategy
        return None

    def update_strategy_usage(self, strategy_name: str, success: bool = True):
        """
        Update strategy usage statistics.

        Args:
            strategy_name: Name of the strategy
            success: Whether the strategy was successful
        """
        strategy = self.get_strategy_by_name(strategy_name)
        if strategy:
            strategy.usage_count += 1
            if success:
                strategy.success_rate = (
                    strategy.success_rate * (strategy.usage_count - 1) + 1
                ) / strategy.usage_count
            else:
                strategy.success_rate = (
                    strategy.success_rate * (strategy.usage_count - 1)
                ) / strategy.usage_count

    def get_strategy_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about strategy usage and success rates.

        Returns:
            Dictionary with strategy statistics
        """
        stats = {
            "total_strategies": len(self.strategies),
            "total_usage": sum(s.usage_count for s in self.strategies),
            "strategies": [],
        }

        for strategy in self.strategies:
            stats["strategies"].append(
                {
                    "name": strategy.name,
                    "usage_count": strategy.usage_count,
                    "success_rate": strategy.success_rate,
                    "priority": strategy.priority,
                }
            )

        return stats
