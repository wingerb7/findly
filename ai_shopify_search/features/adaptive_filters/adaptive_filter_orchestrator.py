#!/usr/bin/env python3
"""
Adaptive Filter Orchestrator Module

This module provides the main orchestration for adaptive filter functionality.
"""

import logging
from typing import Any, Dict, List, Optional

from .adaptive_filter_types import AdaptiveFilterResult, FilterStrategy
from .filter_applicator import FilterApplicator
from .filter_strategies import FilterStrategyManager
from .performance_analyzer import PerformanceAnalyzer
from .strategy_selector import StrategySelector

logger = logging.getLogger(__name__)

# Constants
DEFAULT_MIN_IMPROVEMENT_THRESHOLD = 0.1  # 10% improvement required


class AdaptiveFilterOrchestrator:
    """
    Main orchestrator for adaptive filtering functionality.

    Provides a unified interface for all adaptive filter operations
    including performance analysis, strategy selection, and filter application.
    """

    def __init__(self, max_strategies_per_query: int = 3):
        """
        Initialize the adaptive filter orchestrator.

        Args:
            max_strategies_per_query: Maximum number of strategies to apply per query
        """
        self.filter_strategy_manager = FilterStrategyManager()
        self.performance_analyzer = PerformanceAnalyzer()
        self.strategy_selector = StrategySelector(max_strategies_per_query)
        self.filter_applicator = FilterApplicator()
        self.min_improvement_threshold = DEFAULT_MIN_IMPROVEMENT_THRESHOLD
        logger.info("Initialized AdaptiveFilterOrchestrator")

    def analyze_and_improve_results(
        self,
        original_results: List[Dict[str, Any]],
        query_analysis: Dict[str, Any],
        search_service,
    ) -> AdaptiveFilterResult:
        """
        Analyze search performance and apply adaptive filters to improve results.

        Args:
            original_results: Original search results
            query_analysis: Query analysis data
            search_service: Search service for re-querying

        Returns:
            AdaptiveFilterResult with improved results
        """
        try:
            # Analyze current performance
            performance_analysis = self.performance_analyzer.analyze_search_performance(
                original_results, query_analysis
            )

            if not performance_analysis["needs_improvement"]:
                return AdaptiveFilterResult(
                    original_results=original_results,
                    improved_results=original_results,
                    applied_strategies=[],
                    improvement_score=0.0,
                    filters_applied={},
                    reasoning="No improvement needed",
                )

            # Select strategies
            available_strategies = self.filter_strategy_manager.get_strategies()
            selected_strategies = self.strategy_selector.select_adaptive_strategies(
                performance_analysis, available_strategies
            )

            if not selected_strategies:
                return AdaptiveFilterResult(
                    original_results=original_results,
                    improved_results=original_results,
                    applied_strategies=[],
                    improvement_score=0.0,
                    filters_applied={},
                    reasoning="No applicable strategies found",
                )

            # Apply strategies
            result = self.filter_applicator.apply_adaptive_filters(
                original_results, query_analysis, selected_strategies, search_service
            )

            # Only return improved results if there's significant improvement
            if result.improvement_score < self.min_improvement_threshold:
                return AdaptiveFilterResult(
                    original_results=original_results,
                    improved_results=original_results,
                    applied_strategies=[],
                    improvement_score=0.0,
                    filters_applied={},
                    reasoning=f"Improvement too small ({result.improvement_score:.3f} < {self.min_improvement_threshold})",
                )

            return result

        except Exception as e:
            logger.error(f"Error analyzing and improving results: {e}")
            return AdaptiveFilterResult(
                original_results=original_results,
                improved_results=original_results,
                applied_strategies=[],
                improvement_score=0.0,
                filters_applied={},
                reasoning=f"Error: {str(e)}",
            )

    def get_adaptive_filters(
        self, query: str, current_results: List[Dict[str, Any]], search_service
    ) -> Dict[str, Any]:
        """
        Get adaptive filters for the current search context.

        Args:
            query: Search query
            current_results: Current search results
            search_service: Search service

        Returns:
            Dictionary with adaptive filter information
        """
        try:
            # Analyze current search performance
            query_analysis = {
                "query": query,
                "result_count": len(current_results),
                "has_price_intent": self._has_price_intent(query),
                "has_category_intent": self._has_category_intent(query),
            }

            performance_analysis = self.performance_analyzer.analyze_search_performance(
                current_results, query_analysis
            )

            # Select appropriate strategies
            available_strategies = self.filter_strategy_manager.get_strategies()
            strategies = self.strategy_selector.select_adaptive_strategies(
                performance_analysis, available_strategies
            )

            # Apply adaptive filtering
            if strategies:
                result = self.analyze_and_improve_results(
                    current_results, query_analysis, search_service
                )
                return {
                    "filters_applied": result.filters_applied,
                    "improvement_score": result.improvement_score,
                    "strategies_used": result.applied_strategies,
                    "reasoning": result.reasoning,
                }

            return {
                "filters_applied": {},
                "improvement_score": 0.0,
                "strategies_used": [],
                "reasoning": "No adaptive filters needed",
            }

        except Exception as e:
            logger.error(f"Error getting adaptive filters: {e}")
            return {
                "filters_applied": {},
                "improvement_score": 0.0,
                "strategies_used": [],
                "reasoning": f"Error: {str(e)}",
            }

    def _has_price_intent(self, query: str) -> bool:
        """
        Check if query has price intent.

        Args:
            query: Search query

        Returns:
            True if query has price intent, False otherwise
        """
        price_keywords = [
            "euro",
            "€",
            "prijs",
            "price",
            "onder",
            "boven",
            "tussen",
            "max",
            "min",
        ]
        return any(keyword in query.lower() for keyword in price_keywords)

    def _has_category_intent(self, query: str) -> bool:
        """
        Check if query has category intent.

        Args:
            query: Search query

        Returns:
            True if query has category intent, False otherwise
        """
        category_keywords = [
            "categorie",
            "category",
            "type",
            "soort",
            "kleding",
            "elektronica",
        ]
        return any(keyword in query.lower() for keyword in category_keywords)

    def get_strategy_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about strategy usage and success rates.

        Returns:
            Dictionary with strategy statistics
        """
        return self.filter_strategy_manager.get_strategy_statistics()

    def update_strategy_usage(self, strategy_name: str, success: bool = True):
        """
        Update strategy usage statistics.

        Args:
            strategy_name: Name of the strategy
            success: Whether the strategy was successful
        """
        self.filter_strategy_manager.update_strategy_usage(strategy_name, success)
