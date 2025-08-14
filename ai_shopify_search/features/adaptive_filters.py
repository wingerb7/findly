#!/usr/bin/env python3
"""
Adaptive Filters Module - Backward Compatibility Layer

This module provides backward compatibility for the old adaptive_filters interface.
It now uses the new modular structure under the hood.
"""

import logging
from typing import Any, Dict, List

from .adaptive_filters import AdaptiveFilterOrchestrator

logger = logging.getLogger(__name__)

# Initialize the orchestrator
_orchestrator = AdaptiveFilterOrchestrator()


def get_adaptive_filters(
    query: str, current_results: List[Dict[str, Any]], search_service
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
    return _orchestrator.get_adaptive_filters(query, current_results, search_service)


def analyze_and_improve_results(
    original_results: List[Dict[str, Any]],
    query_analysis: Dict[str, Any],
    search_service,
) -> Any:
    """
    Analyze search performance and apply adaptive filters to improve results.

    Args:
        original_results: Original search results
        query_analysis: Query analysis data
        search_service: Search service for re-querying

        Returns:
        AdaptiveFilterResult with improved results
    """
    return _orchestrator.analyze_and_improve_results(
        original_results, query_analysis, search_service
    )


def get_strategy_statistics() -> Dict[str, Any]:
    """
    Get statistics about strategy usage and success rates.

        Returns:
        Dictionary with strategy statistics
    """
    return _orchestrator.get_strategy_statistics()


# Export the orchestrator for advanced usage
AdaptiveFilterOrchestrator = AdaptiveFilterOrchestrator
