#!/usr/bin/env python3
"""
Filter Applicator Module

This module provides filter application and result improvement functionality.
"""

import logging
from typing import Any, Dict, List, Optional

from .adaptive_filter_types import AdaptiveFilterResult, FilterStrategy

logger = logging.getLogger(__name__)


class FilterApplicator:
    """
    Applicator for adaptive filters.

    Provides methods for applying filter strategies and improving search results.
    """

    def __init__(self):
        """Initialize the filter applicator."""
        logger.info("Initialized FilterApplicator")

    def apply_adaptive_filters(
        self,
        original_results: List[Dict[str, Any]],
        query_analysis: Dict[str, Any],
        selected_strategies: List[FilterStrategy],
        search_service,
    ) -> AdaptiveFilterResult:
        """
        Apply adaptive filters to improve search results.

        Args:
            original_results: Original search results
            query_analysis: Query analysis data
            selected_strategies: Selected strategies to apply
            search_service: Search service for re-querying

        Returns:
            AdaptiveFilterResult with improved results
        """
        if not selected_strategies:
            return AdaptiveFilterResult(
                original_results=original_results,
                improved_results=original_results,
                applied_strategies=[],
                improvement_score=0.0,
                filters_applied={},
                reasoning="No strategies selected",
            )

        # Apply strategies
        improved_results = original_results.copy()
        applied_strategies = []
        filters_applied = {}

        for strategy in selected_strategies:
            try:
                # Apply the strategy
                strategy_result = self._apply_strategy(
                    strategy, improved_results, search_service
                )

                if strategy_result:
                    improved_results = strategy_result
                    applied_strategies.append(strategy.name)
                    filters_applied.update(strategy.filter_actions)

                    # Update strategy usage
                    strategy.usage_count += 1

                    logger.info(f"Applied adaptive filter strategy: {strategy.name}")

            except Exception as e:
                logger.warning(f"Failed to apply strategy {strategy.name}: {e}")
                continue

        # Calculate improvement
        improvement_score = self._calculate_improvement_score(
            original_results, improved_results
        )

        reasoning = f"Applied {len(applied_strategies)} strategies: {', '.join(applied_strategies)}"

        return AdaptiveFilterResult(
            original_results=original_results,
            improved_results=improved_results,
            applied_strategies=applied_strategies,
            improvement_score=improvement_score,
            filters_applied=filters_applied,
            reasoning=reasoning,
        )

    def _apply_strategy(
        self,
        strategy: FilterStrategy,
        current_results: List[Dict[str, Any]],
        search_service,
    ) -> Optional[List[Dict[str, Any]]]:
        """
        Apply a specific filter strategy.

        Args:
            strategy: Strategy to apply
            current_results: Current search results
            search_service: Search service for re-querying

        Returns:
            Improved results or None if strategy failed
        """
        actions = strategy.filter_actions

        # This is a simplified implementation
        # In a real implementation, you would integrate with the actual search service

        if "remove_all_filters" in actions and actions["remove_all_filters"]:
            # Remove all filters and broaden search
            return self._broaden_search(current_results, search_service)

        elif "price_range" in actions:
            # Apply price range filter
            price_range = actions["price_range"]
            return self._apply_price_filter(current_results, price_range)

        elif "category_expansion" in actions and actions["category_expansion"]:
            # Expand category search
            return self._expand_categories(current_results, search_service)

        elif "force_diversity" in actions and actions["force_diversity"]:
            # Force diversity in results
            return self._force_diversity(
                current_results, actions.get("max_similar_items", 3)
            )

        elif "material_fallback" in actions and actions["material_fallback"]:
            # Apply material fallback
            return self._apply_material_fallback(current_results)

        elif "color_fallback" in actions and actions["color_fallback"]:
            # Apply color fallback
            return self._apply_color_fallback(current_results)

        return None

    def _broaden_search(
        self, results: List[Dict[str, Any]], search_service
    ) -> List[Dict[str, Any]]:
        """
        Broaden the search to get more results.

        Args:
            results: Current results
            search_service: Search service

        Returns:
            Broadened results
        """
        # This would integrate with the actual search service
        # For now, return the original results
        return results

    def _apply_price_filter(
        self, results: List[Dict[str, Any]], price_range: Dict[str, float]
    ) -> List[Dict[str, Any]]:
        """
        Apply price range filter.

        Args:
            results: Search results
            price_range: Price range to apply

        Returns:
            Filtered results
        """
        min_price = price_range.get("min", 0)
        max_price = price_range.get("max", float("inf"))

        filtered_results = []
        for result in results:
            price = result.get("price", 0)
            if min_price <= price <= max_price:
                filtered_results.append(result)

        return filtered_results

    def _expand_categories(
        self, results: List[Dict[str, Any]], search_service
    ) -> List[Dict[str, Any]]:
        """
        Expand category search.

        Args:
            results: Current results
            search_service: Search service

        Returns:
            Expanded results
        """
        # This would integrate with the actual search service
        return results

    def _force_diversity(
        self, results: List[Dict[str, Any]], max_similar: int
    ) -> List[Dict[str, Any]]:
        """
        Force diversity by limiting similar results.

        Args:
            results: Search results
            max_similar: Maximum similar items

        Returns:
            Diverse results
        """
        if len(results) <= max_similar:
            return results

        # Simple diversity implementation - take every nth result
        step = len(results) // max_similar
        diverse_results = []

        for i in range(0, len(results), step):
            if len(diverse_results) < max_similar:
                diverse_results.append(results[i])

        return diverse_results

    def _apply_material_fallback(
        self, results: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Apply material fallback strategy.

        Args:
            results: Search results

        Returns:
            Results with material fallback applied
        """
        # This would look for similar materials or remove material constraints
        return results

    def _apply_color_fallback(
        self, results: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Apply color fallback strategy.

        Args:
            results: Search results

        Returns:
            Results with color fallback applied
        """
        # This would look for similar colors or include neutral colors
        return results

    def _calculate_improvement_score(
        self,
        original_results: List[Dict[str, Any]],
        improved_results: List[Dict[str, Any]],
    ) -> float:
        """
        Calculate improvement score between original and improved results.

        Args:
            original_results: Original results
            improved_results: Improved results

        Returns:
            Improvement score
        """
        if not original_results or not improved_results:
            return 0.0

        # Calculate metrics for both result sets
        original_metrics = self._calculate_result_metrics(original_results)
        improved_metrics = self._calculate_result_metrics(improved_results)

        # Calculate improvement for each metric
        improvements = []

        if original_metrics["avg_score"] > 0:
            score_improvement = (
                improved_metrics["avg_score"] - original_metrics["avg_score"]
            ) / original_metrics["avg_score"]
            improvements.append(max(0, score_improvement))

        if original_metrics["result_count"] > 0:
            count_improvement = (
                improved_metrics["result_count"] - original_metrics["result_count"]
            ) / original_metrics["result_count"]
            improvements.append(max(0, count_improvement))

        if original_metrics["diversity_score"] > 0:
            diversity_improvement = (
                improved_metrics["diversity_score"]
                - original_metrics["diversity_score"]
            ) / original_metrics["diversity_score"]
            improvements.append(max(0, diversity_improvement))

        return sum(improvements) / len(improvements) if improvements else 0.0

    def _calculate_result_metrics(
        self, results: List[Dict[str, Any]]
    ) -> Dict[str, float]:
        """
        Calculate metrics for a result set.

        Args:
            results: Search results

        Returns:
            Dictionary with result metrics
        """
        if not results:
            return {"avg_score": 0.0, "result_count": 0, "diversity_score": 0.0}

        scores = [r.get("similarity", 0) for r in results]

        return {
            "avg_score": sum(scores) / len(scores) if scores else 0.0,
            "result_count": len(results),
            "diversity_score": self._calculate_diversity_score(results),
        }

    def _calculate_diversity_score(self, results: List[Dict[str, Any]]) -> float:
        """
        Calculate diversity score.

        Args:
            results: Search results

        Returns:
            Diversity score
        """
        if len(results) < 2:
            return 0.0

        # Calculate diversity based on different attributes
        categories = set()
        brands = set()
        colors = set()

        for result in results:
            tags = result.get("tags", [])
            for tag in tags:
                if any(
                    cat in tag.lower()
                    for cat in ["schoenen", "jas", "shirt", "broek", "jurk"]
                ):
                    categories.add(tag)
                elif any(
                    brand in tag.lower()
                    for brand in ["urbanwear", "fashionista", "stylehub"]
                ):
                    brands.add(tag)
                elif any(
                    color in tag.lower()
                    for color in ["zwart", "rood", "blauw", "wit", "groen"]
                ):
                    colors.add(tag)

        diversity_factors = [
            len(categories) / len(results),
            len(brands) / len(results),
            len(colors) / len(results),
        ]

        return sum(diversity_factors) / len(diversity_factors)
