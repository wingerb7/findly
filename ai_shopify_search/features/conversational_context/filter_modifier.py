#!/usr/bin/env python3
"""
Filter Modifier Module

This module provides filter modification logic for conversational context.
"""

import logging
from typing import Any, Dict

logger = logging.getLogger(__name__)

# Constants
DEFAULT_MAX_PRICE = 1000
DEFAULT_LIMIT = 25
DEFAULT_MAX_LIMIT = 100
DEFAULT_MIN_LIMIT = 10

# Price modification factors
PRICE_INCREASE_FACTOR = 1.2
PRICE_DECREASE_FACTOR = 0.8


class FilterModifier:
    """
    Modifier for conversational filters.

    Provides methods for applying conversational modifications to filters.
    """

    def __init__(self):
        """Initialize the filter modifier."""
        logger.info("Initialized FilterModifier")

    def apply_conversational_modification(
        self, current_filters: Dict[str, Any], modification: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Apply conversational modification to current filters.

        Args:
            current_filters: Current filter state
            modification: Modification to apply

        Returns:
            Modified filters
        """
        try:
            new_filters = current_filters.copy()

            # Apply price modification
            self._apply_price_modification(new_filters, modification)

            # Apply color modification
            self._apply_color_modification(new_filters, modification)

            # Apply style modification
            self._apply_style_modification(new_filters, modification)

            # Apply brand modification
            self._apply_brand_modification(new_filters, modification)

            # Apply quantity modification
            self._apply_quantity_modification(new_filters, modification)

            return new_filters

        except Exception as e:
            logger.error(f"Error applying conversational modification: {e}")
            return current_filters

    def _apply_price_modification(
        self, new_filters: Dict[str, Any], modification: Dict[str, Any]
    ) -> None:
        """
        Apply price modification to filters.

        Args:
            new_filters: Filters to modify
            modification: Modification data
        """
        if modification.get("modification") == "increase_price":
            current_max = new_filters.get("max_price", DEFAULT_MAX_PRICE)
            new_filters["max_price"] = int(current_max * PRICE_INCREASE_FACTOR)
            new_filters["price_modified"] = True
        elif modification.get("modification") == "decrease_price":
            current_max = new_filters.get("max_price", DEFAULT_MAX_PRICE)
            new_filters["max_price"] = int(current_max * PRICE_DECREASE_FACTOR)
            new_filters["price_modified"] = True

    def _apply_color_modification(
        self, new_filters: Dict[str, Any], modification: Dict[str, Any]
    ) -> None:
        """
        Apply color modification to filters.

        Args:
            new_filters: Filters to modify
            modification: Modification data
        """
        if modification.get("modification") == "set_color":
            new_filters["color"] = modification.get("color")
            new_filters["color_modified"] = True

    def _apply_style_modification(
        self, new_filters: Dict[str, Any], modification: Dict[str, Any]
    ) -> None:
        """
        Apply style modification to filters.

        Args:
            new_filters: Filters to modify
            modification: Modification data
        """
        if modification.get("modification") == "set_style":
            new_filters["style"] = modification.get("style")
            new_filters["style_modified"] = True

    def _apply_brand_modification(
        self, new_filters: Dict[str, Any], modification: Dict[str, Any]
    ) -> None:
        """
        Apply brand modification to filters.

        Args:
            new_filters: Filters to modify
            modification: Modification data
        """
        if modification.get("modification") == "set_brand":
            new_filters["brand"] = modification.get("brand")
            new_filters["brand_modified"] = True

    def _apply_quantity_modification(
        self, new_filters: Dict[str, Any], modification: Dict[str, Any]
    ) -> None:
        """
        Apply quantity modification to filters.

        Args:
            new_filters: Filters to modify
            modification: Modification data
        """
        if modification.get("modification") == "increase_limit":
            current_limit = new_filters.get("limit", DEFAULT_LIMIT)
            new_filters["limit"] = min(current_limit * 2, DEFAULT_MAX_LIMIT)
            new_filters["limit_modified"] = True
        elif modification.get("modification") == "decrease_limit":
            current_limit = new_filters.get("limit", DEFAULT_LIMIT)
            new_filters["limit"] = max(current_limit // 2, DEFAULT_MIN_LIMIT)
            new_filters["limit_modified"] = True
