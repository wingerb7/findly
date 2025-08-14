#!/usr/bin/env python3
"""
Performance Analyzer Module

This module provides performance analysis and metrics calculation for adaptive filtering.
"""

import logging
import statistics
from typing import Any, Dict, List

logger = logging.getLogger(__name__)

# Score thresholds
SCORE_THRESHOLDS = {"POOR": 0.6, "FAIR": 0.7, "GOOD": 0.8}

# Result count thresholds
RESULT_COUNT_THRESHOLDS = {"LOW": 5, "MEDIUM": 8, "HIGH": 15}

# Category coverage thresholds
CATEGORY_COVERAGE_THRESHOLDS = {"LOW": 0.3, "MEDIUM": 0.5, "HIGH": 0.7}


class PerformanceAnalyzer:
    """
    Analyzer for search performance metrics.

    Provides methods for analyzing search results and calculating performance metrics.
    """

    def __init__(self):
        """Initialize the performance analyzer."""
        logger.info("Initialized PerformanceAnalyzer")

    def analyze_search_performance(
        self, results: List[Dict[str, Any]], query_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Analyze search performance to determine if adaptive filtering is needed.

        Args:
            results: Search results
            query_analysis: Query analysis data

        Returns:
            Dictionary with performance analysis
        """
        if not results:
            return {"needs_improvement": True, "issues": ["no_results"], "metrics": {}}

        # Calculate performance metrics using helper
        metrics = self._calculate_performance_metrics(results, query_analysis)

        # Identify issues using helper
        issues = self._identify_performance_issues(metrics)

        needs_improvement = len(issues) > 0

        return {
            "needs_improvement": needs_improvement,
            "issues": issues,
            "metrics": metrics,
        }

    def _calculate_performance_metrics(
        self, results: List[Dict[str, Any]], query_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calculate performance metrics for search results.

        Args:
            results: Search results
            query_analysis: Query analysis data

        Returns:
            Dictionary with performance metrics
        """
        if not results:
            return {}

        scores = [r.get("similarity", 0) for r in results]
        prices = [r.get("price", 0) for r in results if r.get("price")]

        return {
            "avg_score": statistics.mean(scores) if scores else 0,
            "result_count": len(results),
            "avg_price_top5": statistics.mean(prices[:5]) if prices else 0,
            "price_range": max(prices) - min(prices) if len(prices) > 1 else 0,
            "category_coverage": self._calculate_category_coverage(results),
            "diversity_score": self._calculate_diversity_score(results),
            "material_intent_detected": "material_intent"
            in query_analysis.get("detected_intents", {}),
            "color_intent_detected": "color_intent"
            in query_analysis.get("detected_intents", {}),
            "has_price_intent": query_analysis.get("has_price_intent", False),
            "has_category_intent": query_analysis.get("has_category_intent", False),
        }

    def _identify_performance_issues(self, metrics: Dict[str, Any]) -> List[str]:
        """
        Identify performance issues based on metrics.

        Args:
            metrics: Performance metrics

        Returns:
            List of identified issues
        """
        issues = []

        if metrics.get("avg_score", 0) < SCORE_THRESHOLDS["POOR"]:
            issues.append("low_relevance")

        if metrics.get("result_count", 0) < RESULT_COUNT_THRESHOLDS["LOW"]:
            issues.append("insufficient_results")

        if metrics.get("category_coverage", 0) < CATEGORY_COVERAGE_THRESHOLDS["LOW"]:
            issues.append("low_category_coverage")

        if metrics.get("diversity_score", 0) < 0.4:
            issues.append("low_diversity")

        return issues

    def _calculate_category_coverage(self, results: List[Dict[str, Any]]) -> float:
        """
        Calculate category coverage score.

        Args:
            results: Search results

        Returns:
            Category coverage score
        """
        if not results:
            return 0.0

        categories = set()
        for result in results:
            tags = result.get("tags", [])
            for tag in tags:
                if any(
                    cat in tag.lower()
                    for cat in ["schoenen", "jas", "shirt", "broek", "jurk"]
                ):
                    categories.add(tag)

        return len(categories) / len(results)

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

        return statistics.mean(diversity_factors)

    def calculate_improvement_score(
        self,
        original_results: List[Dict[str, Any]],
        improved_results: List[Dict[str, Any]],
    ) -> float:
        """
        Calculate improvement score between original and improved results.

        Args:
            original_results: Original search results
            improved_results: Improved search results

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

        return statistics.mean(improvements) if improvements else 0.0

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
            "avg_score": statistics.mean(scores) if scores else 0.0,
            "result_count": len(results),
            "diversity_score": self._calculate_diversity_score(results),
        }
