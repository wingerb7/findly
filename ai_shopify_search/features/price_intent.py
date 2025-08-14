#!/usr/bin/env python3
"""
Price Intent Module - Backward Compatibility Layer

This module provides backward compatibility for the old price_intent interface.
It now uses the new modular structure under the hood.
"""

import logging
from typing import Optional, Tuple

from .price_intent import PriceIntentOrchestrator

logger = logging.getLogger(__name__)

# Initialize the orchestrator
_orchestrator = PriceIntentOrchestrator()


def get_price_range(query: str) -> Tuple[Optional[float], Optional[float], float, str]:
    """
    Get price range with confidence and method.

    Args:
        query: Query string to analyze

    Returns:
        Tuple of (min_price, max_price, confidence, method)
    """
    return _orchestrator.get_price_range(query)


def clean_query_from_price_intent(query: str) -> str:
    """
    Clean query from price intent.

    Args:
        query: Query string to clean

    Returns:
        Cleaned query string
    """
    return _orchestrator.clean_query_from_price_intent(query)


def format_price_message(min_price: Optional[float], max_price: Optional[float]) -> str:
    """
    Format user-friendly price message.

    Args:
        min_price: Minimum price
        max_price: Maximum price

    Returns:
        Formatted price message
    """
    return _orchestrator.format_price_message(min_price, max_price)


def extract_price_intent(query: str) -> Tuple[Optional[float], Optional[float], float]:
    """
    Extract price intent using pattern extraction.

    Args:
        query: Query string to analyze

    Returns:
        Tuple of (min_price, max_price, confidence)
    """
    return _orchestrator.extract_price_intent(query)


def get_store_price_statistics() -> dict:
    """
    Get store price statistics.

    Returns:
        Dictionary with price statistics
    """
    return _orchestrator.get_store_price_statistics()


# Export the orchestrator for advanced usage
PriceIntentOrchestrator = PriceIntentOrchestrator
