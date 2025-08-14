#!/usr/bin/env python3
"""
Strategy Selector Module

This module provides strategy selection and application logic for adaptive filtering.
"""

import logging
from typing import Any, Dict, List

from .adaptive_filter_types import FilterStrategy

logger = logging.getLogger(__name__)

# Constants
DEFAULT_MAX_STRATEGIES_PER_QUERY = 3


class StrategySelector:
    """
    Selector for adaptive filter strategies.

    Provides methods for selecting and applying filter strategies based on performance analysis.
    """

    def __init__(
        self, max_strategies_per_query: int = DEFAULT_MAX_STRATEGIES_PER_QUERY
    ):
        """
        Initialize the strategy selector.

        Args:
            max_strategies_per_query: Maximum number of strategies to apply per query
        """
        self.max_strategies_per_query = max_strategies_per_query
        logger.info(
            f"Initialized StrategySelector with max_strategies_per_query={max_strategies_per_query}"
        )

    def select_adaptive_strategies(
        self,
        performance_analysis: Dict[str, Any],
        available_strategies: List[FilterStrategy],
    ) -> List[FilterStrategy]:
        """
        Select appropriate filter strategies based on performance analysis.

        Args:
            performance_analysis: Performance analysis results
            available_strategies: List of available strategies

        Returns:
            List of selected strategies
        """
        if not performance_analysis["needs_improvement"]:
            return []

        applicable_strategies = []
        metrics = performance_analysis["metrics"]
        issues = performance_analysis["issues"]

        for strategy in available_strategies:
            if self._strategy_applies(strategy, metrics, issues):
                applicable_strategies.append(strategy)

        # Sort by priority (lower number = higher priority) and success rate
        applicable_strategies.sort(key=lambda s: (s.priority, -s.success_rate))

        # Limit to max strategies per query
        return applicable_strategies[: self.max_strategies_per_query]

    def _strategy_applies(
        self, strategy: FilterStrategy, metrics: Dict[str, Any], issues: List[str]
    ) -> bool:
        """
        Check if a strategy applies to the current situation.

        Args:
            strategy: Filter strategy to check
            metrics: Performance metrics
            issues: Identified issues

        Returns:
            True if strategy applies, False otherwise
        """
        conditions = strategy.trigger_conditions

        for condition_key, condition_value in conditions.items():
            if condition_key in metrics:
                metric_value = metrics[condition_key]

                if isinstance(condition_value, dict):
                    # Range condition
                    if (
                        "min" in condition_value
                        and metric_value < condition_value["min"]
                    ):
                        return False
                    if (
                        "max" in condition_value
                        and metric_value > condition_value["max"]
                    ):
                        return False
                elif isinstance(condition_value, bool):
                    # Boolean condition
                    if metric_value != condition_value:
                        return False
                else:
                    # Exact match condition
                    if metric_value != condition_value:
                        return False

        return True

    def rank_strategies(self, strategies: List[FilterStrategy]) -> List[FilterStrategy]:
        """
        Rank strategies by priority and success rate.

        Args:
            strategies: List of strategies to rank

        Returns:
            Ranked list of strategies
        """
        return sorted(strategies, key=lambda s: (s.priority, -s.success_rate))

    def validate_strategy_application(
        self, strategy: FilterStrategy, current_results: List[Dict[str, Any]]
    ) -> bool:
        """
        Validate if a strategy can be applied to current results.

        Args:
            strategy: Strategy to validate
            current_results: Current search results

        Returns:
            True if strategy can be applied, False otherwise
        """
        try:
            # Check if we have enough results to apply the strategy
            if len(current_results) < 2:
                return False

            # Check if strategy has valid actions
            if not strategy.filter_actions:
                return False

            # Check if strategy is not overused
            if strategy.usage_count > 100:  # Arbitrary limit
                return False

            return True

        except Exception as e:
            logger.error(f"Error validating strategy application: {e}")
            return False

    def get_strategy_effectiveness(self, strategy: FilterStrategy) -> float:
        """
        Calculate strategy effectiveness based on success rate and usage.

        Args:
            strategy: Strategy to evaluate

        Returns:
            Effectiveness score between 0.0 and 1.0
        """
        try:
            # Base effectiveness is the success rate
            effectiveness = strategy.success_rate

            # Adjust based on usage count (more usage = more reliable)
            usage_factor = min(1.0, strategy.usage_count / 50.0)
            effectiveness *= 0.5 + 0.5 * usage_factor

            return min(1.0, effectiveness)

        except Exception as e:
            logger.error(f"Error calculating strategy effectiveness: {e}")
            return 0.0
