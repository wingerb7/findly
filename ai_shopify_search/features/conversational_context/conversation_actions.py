#!/usr/bin/env python3
"""
Conversation Actions Module

This module provides conversation action definitions and enums.
"""

import logging
from enum import Enum

logger = logging.getLogger(__name__)


class ConversationAction(Enum):
    """Types of conversation actions"""

    PRICE_UP = "price_up"
    PRICE_DOWN = "price_down"
    COLOR_CHANGE = "color_change"
    STYLE_CHANGE = "style_change"
    BRAND_CHANGE = "brand_change"
    CATEGORY_CHANGE = "category_change"
    QUANTITY_MORE = "quantity_more"
    QUANTITY_LESS = "quantity_less"
    MATERIAL_CHANGE = "material_change"
    GENERAL_REFINE = "general_refine"

    @classmethod
    def from_string(cls, action_string: str) -> "ConversationAction":
        """
        Create ConversationAction from string.

        Args:
            action_string: Action string

        Returns:
            ConversationAction enum value
        """
        try:
            return cls(action_string)
        except ValueError:
            logger.warning(f"Unknown conversation action: {action_string}")
            return cls.GENERAL_REFINE

    def to_dict(self) -> dict:
        """
        Convert action to dictionary.

        Returns:
            Dictionary representation of the action
        """
        return {"action": self.value, "action_type": self.name}
