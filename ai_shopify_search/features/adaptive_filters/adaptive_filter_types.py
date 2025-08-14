#!/usr/bin/env python3
"""
Adaptive Filter Types Module

This module provides the core dataclasses for adaptive filtering.
"""

from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class FilterStrategy:
    """Represents a filter strategy with conditions and actions."""

    name: str
    trigger_conditions: Dict[str, Any]  # When to apply this strategy
    filter_actions: Dict[str, Any]  # What filters to apply
    priority: int  # Higher priority = applied first
    success_rate: float  # Historical success rate
    usage_count: int  # How often used


@dataclass
class AdaptiveFilterResult:
    """Result of adaptive filtering."""

    original_results: List[Dict[str, Any]]
    improved_results: List[Dict[str, Any]]
    applied_strategies: List[str]
    improvement_score: float
    filters_applied: Dict[str, Any]
    reasoning: str
