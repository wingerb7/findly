#!/usr/bin/env python3
"""
Query Interpreter Module

This module provides query interpretation logic for conversational context.
"""

import logging
from typing import Any, Dict, Optional

from .conversation_actions import ConversationAction

logger = logging.getLogger(__name__)


class QueryInterpreter:
    """
    Interpreter for conversational queries.

    Provides methods for interpreting conversational input like 'nee, duurder' or 'meer blauw'.
    """

    def __init__(self):
        """Initialize the query interpreter."""
        logger.info("Initialized QueryInterpreter")

    def interpret_conversational_query(self, user_input: str) -> Dict[str, Any]:
        """
        Interpret conversational input like 'nee, duurder' or 'meer blauw'.

        Args:
            user_input: User input to interpret

        Returns:
            Dictionary with interpreted action and data
        """
        try:
            user_input_lower = user_input.lower().strip()

            # Detect price modification
            price_mod = self._detect_price_modification(user_input_lower)
            if price_mod:
                return price_mod

            # Detect color modification
            color_mod = self._detect_color_modification(user_input_lower)
            if color_mod:
                return color_mod

            # Detect quantity modification
            quantity_mod = self._detect_quantity_modification(user_input_lower)
            if quantity_mod:
                return quantity_mod

            # Detect style modification
            style_mod = self._detect_style_modification(user_input_lower)
            if style_mod:
                return style_mod

            # Detect brand modification
            brand_mod = self._detect_brand_modification(user_input_lower)
            if brand_mod:
                return brand_mod

            # Detect general refinement
            general_refine = self._detect_general_refinement(user_input_lower)
            if general_refine:
                return general_refine

            # Default: treat as new search
            return {"action": "new_search", "query": user_input}

        except Exception as e:
            logger.error(f"Error interpreting conversational query: {e}")
            return {"action": "new_search", "query": user_input}

    def _detect_price_modification(
        self, user_input_lower: str
    ) -> Optional[Dict[str, Any]]:
        """
        Detect price-related modifications in user input.

        Args:
            user_input_lower: Lowercase user input

        Returns:
            Price modification data or None
        """
        if any(
            word in user_input_lower
            for word in ["duurder", "hoger", "boven", "meer geld"]
        ):
            return {
                "action": ConversationAction.PRICE_UP.value,
                "modification": "increase_price",
            }
        elif any(
            word in user_input_lower
            for word in ["goedkoper", "lager", "onder", "minder geld"]
        ):
            return {
                "action": ConversationAction.PRICE_DOWN.value,
                "modification": "decrease_price",
            }
        return None

    def _detect_color_modification(
        self, user_input_lower: str
    ) -> Optional[Dict[str, Any]]:
        """
        Detect color-related modifications in user input.

        Args:
            user_input_lower: Lowercase user input

        Returns:
            Color modification data or None
        """
        colors = [
            "rood",
            "blauw",
            "groen",
            "geel",
            "zwart",
            "wit",
            "grijs",
            "bruin",
            "paars",
            "oranje",
        ]
        for color in colors:
            if color in user_input_lower:
                return {
                    "action": ConversationAction.COLOR_CHANGE.value,
                    "modification": "set_color",
                    "color": color,
                }
        return None

    def _detect_quantity_modification(
        self, user_input_lower: str
    ) -> Optional[Dict[str, Any]]:
        """
        Detect quantity-related modifications in user input.

        Args:
            user_input_lower: Lowercase user input

        Returns:
            Quantity modification data or None
        """
        if any(
            word in user_input_lower for word in ["meer", "extra", "meer resultaten"]
        ):
            return {
                "action": ConversationAction.QUANTITY_MORE.value,
                "modification": "increase_limit",
            }
        elif any(
            word in user_input_lower
            for word in ["minder", "weinig", "minder resultaten"]
        ):
            return {
                "action": ConversationAction.QUANTITY_LESS.value,
                "modification": "decrease_limit",
            }
        return None

    def _detect_style_modification(
        self, user_input_lower: str
    ) -> Optional[Dict[str, Any]]:
        """
        Detect style-related modifications in user input.

        Args:
            user_input_lower: Lowercase user input

        Returns:
            Style modification data or None
        """
        styles = [
            "sportief",
            "casual",
            "elegant",
            "formeel",
            "streetwear",
            "minimalistisch",
        ]
        for style in styles:
            if style in user_input_lower:
                return {
                    "action": ConversationAction.STYLE_CHANGE.value,
                    "modification": "set_style",
                    "style": style,
                }
        return None

    def _detect_brand_modification(
        self, user_input_lower: str
    ) -> Optional[Dict[str, Any]]:
        """
        Detect brand-related modifications in user input.

        Args:
            user_input_lower: Lowercase user input

        Returns:
            Brand modification data or None
        """
        brands = ["nike", "adidas", "puma", "reebok", "zara", "h&m", "mango"]
        for brand in brands:
            if brand in user_input_lower:
                return {
                    "action": ConversationAction.BRAND_CHANGE.value,
                    "modification": "set_brand",
                    "brand": brand,
                }
        return None

    def _detect_general_refinement(
        self, user_input_lower: str
    ) -> Optional[Dict[str, Any]]:
        """
        Detect general refinement modifications in user input.

        Args:
            user_input_lower: Lowercase user input

        Returns:
            General refinement data or None
        """
        if any(
            word in user_input_lower
            for word in ["nee", "niet", "anders", "iets anders"]
        ):
            return {
                "action": ConversationAction.GENERAL_REFINE.value,
                "modification": "general_refine",
            }
        return None
