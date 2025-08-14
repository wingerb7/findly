#!/usr/bin/env python3
"""
Refinement Types Module

This module provides refinement types and enums functionality.
Extracted from refinement_agent.py for better modularity.
"""

import logging
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Constants
DEFAULT_CONFIDENCE_BASE = 0.8
DEFAULT_CONFIDENCE_FALLBACK = 0.5
DEFAULT_CONFIDENCE_LOW = 0.4
DEFAULT_CONFIDENCE_MEDIUM = 0.6
DEFAULT_CONFIDENCE_HIGH = 0.9


class RefinementType(Enum):
    """Types of refinement suggestions"""

    PRICE = "price"
    STYLE = "style"
    BRAND = "brand"
    COLOR = "color"
    SIZE = "size"
    CATEGORY = "category"
    OCCASION = "occasion"
    SEASON = "season"
    MATERIAL = "material"
    FEATURE = "feature"
    QUANTITY = "quantity"
    CONVERSATIONAL = "conversational"


class RefinementPriority(Enum):
    """Priority levels for refinements"""

    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class RefinementSuggestion:
    """Individual refinement suggestion"""

    refinement_id: str
    type: RefinementType
    title: str
    description: str
    action: str
    confidence: float
    priority: RefinementPriority
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class RefinementContext:
    """Context for generating refinements"""

    search_query: str
    result_count: int
    avg_price: float
    price_range: Dict[str, float]
    categories: List[str]
    brands: List[str]
    colors: List[str]
    materials: List[str]
    user_behavior: Optional[Dict[str, Any]] = None
    search_history: Optional[List[str]] = None


@dataclass
class RefinementResponse:
    """Complete refinement response"""

    query_id: str
    search_query: str
    refinements: List[RefinementSuggestion]
    total_refinements: int
    primary_refinement: Optional[RefinementSuggestion]
    confidence_score: float
    generated_at: datetime
    metadata: Optional[Dict[str, Any]] = None


class RefinementTypeManager:
    """
    Manager for refinement types and related functionality.

    Provides utilities for working with refinement types and priorities.
    """

    def __init__(self):
        """Initialize the refinement type manager."""
        logger.info("Initialized RefinementTypeManager")

    def get_all_refinement_types(self) -> List[RefinementType]:
        """
        Get all available refinement types.

        Returns:
            List of all refinement types
        """
        return list(RefinementType)

    def get_refinement_type_by_name(self, name: str) -> Optional[RefinementType]:
        """
        Get refinement type by name.

        Args:
            name: Name of the refinement type

        Returns:
            RefinementType or None if not found
        """
        try:
            return RefinementType(name.lower())
        except ValueError:
            logger.warning(f"Unknown refinement type: {name}")
            return None

    def get_priority_by_name(self, name: str) -> Optional[RefinementPriority]:
        """
        Get refinement priority by name.

        Args:
            name: Name of the priority

        Returns:
            RefinementPriority or None if not found
        """
        try:
            return RefinementPriority(name.lower())
        except ValueError:
            logger.warning(f"Unknown refinement priority: {name}")
            return None

    def get_confidence_for_priority(self, priority: RefinementPriority) -> float:
        """
        Get confidence score for a priority level.

        Args:
            priority: RefinementPriority

        Returns:
            Confidence score
        """
        confidence_map = {
            RefinementPriority.HIGH: DEFAULT_CONFIDENCE_HIGH,
            RefinementPriority.MEDIUM: DEFAULT_CONFIDENCE_MEDIUM,
            RefinementPriority.LOW: DEFAULT_CONFIDENCE_LOW,
        }
        return confidence_map.get(priority, DEFAULT_CONFIDENCE_MEDIUM)

    def validate_refinement_suggestion(self, suggestion: RefinementSuggestion) -> bool:
        """
        Validate a refinement suggestion.

        Args:
            suggestion: RefinementSuggestion to validate

        Returns:
            True if valid, False otherwise
        """
        try:
            # Check required fields
            if not suggestion.refinement_id:
                logger.warning("Refinement suggestion missing refinement_id")
                return False

            if not suggestion.title:
                logger.warning("Refinement suggestion missing title")
                return False

            if not suggestion.description:
                logger.warning("Refinement suggestion missing description")
                return False

            if not suggestion.action:
                logger.warning("Refinement suggestion missing action")
                return False

            # Check confidence range
            if not (0.0 <= suggestion.confidence <= 1.0):
                logger.warning(f"Invalid confidence score: {suggestion.confidence}")
                return False

            # Check type
            if not isinstance(suggestion.type, RefinementType):
                logger.warning(f"Invalid refinement type: {suggestion.type}")
                return False

            # Check priority
            if not isinstance(suggestion.priority, RefinementPriority):
                logger.warning(f"Invalid refinement priority: {suggestion.priority}")
                return False

            return True

        except Exception as e:
            logger.error(f"Error validating refinement suggestion: {e}")
            return False

    def create_refinement_suggestion(
        self,
        refinement_type: RefinementType,
        title: str,
        description: str,
        action: str,
        priority: RefinementPriority = RefinementPriority.MEDIUM,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> RefinementSuggestion:
        """
        Create a new refinement suggestion.

        Args:
            refinement_type: Type of refinement
            title: Title of the suggestion
            description: Description of the suggestion
            action: Action to take
            priority: Priority level
            metadata: Additional metadata

        Returns:
            RefinementSuggestion object
        """
        import uuid

        suggestion = RefinementSuggestion(
            refinement_id=str(uuid.uuid4()),
            type=refinement_type,
            title=title,
            description=description,
            action=action,
            confidence=self.get_confidence_for_priority(priority),
            priority=priority,
            metadata=metadata or {},
        )

        if not self.validate_refinement_suggestion(suggestion):
            raise ValueError("Invalid refinement suggestion")

        return suggestion

    def get_refinement_type_info(
        self, refinement_type: RefinementType
    ) -> Dict[str, Any]:
        """
        Get information about a refinement type.

        Args:
            refinement_type: RefinementType

        Returns:
            Dictionary with type information
        """
        type_info = {
            RefinementType.PRICE: {
                "name": "Price",
                "description": "Price-based refinements",
                "category": "financial",
            },
            RefinementType.STYLE: {
                "name": "Style",
                "description": "Style-based refinements",
                "category": "aesthetic",
            },
            RefinementType.BRAND: {
                "name": "Brand",
                "description": "Brand-based refinements",
                "category": "branding",
            },
            RefinementType.COLOR: {
                "name": "Color",
                "description": "Color-based refinements",
                "category": "aesthetic",
            },
            RefinementType.SIZE: {
                "name": "Size",
                "description": "Size-based refinements",
                "category": "physical",
            },
            RefinementType.CATEGORY: {
                "name": "Category",
                "description": "Category-based refinements",
                "category": "classification",
            },
            RefinementType.OCCASION: {
                "name": "Occasion",
                "description": "Occasion-based refinements",
                "category": "contextual",
            },
            RefinementType.SEASON: {
                "name": "Season",
                "description": "Season-based refinements",
                "category": "temporal",
            },
            RefinementType.MATERIAL: {
                "name": "Material",
                "description": "Material-based refinements",
                "category": "physical",
            },
            RefinementType.FEATURE: {
                "name": "Feature",
                "description": "Feature-based refinements",
                "category": "functional",
            },
            RefinementType.QUANTITY: {
                "name": "Quantity",
                "description": "Quantity-based refinements",
                "category": "numerical",
            },
            RefinementType.CONVERSATIONAL: {
                "name": "Conversational",
                "description": "Conversational refinements",
                "category": "interactive",
            },
        }

        return type_info.get(
            refinement_type,
            {
                "name": refinement_type.value.title(),
                "description": f"{refinement_type.value}-based refinements",
                "category": "general",
            },
        )

    def get_refinement_types_by_category(self, category: str) -> List[RefinementType]:
        """
        Get refinement types by category.

        Args:
            category: Category name

        Returns:
            List of refinement types in the category
        """
        category_map = {
            "financial": [RefinementType.PRICE],
            "aesthetic": [RefinementType.STYLE, RefinementType.COLOR],
            "branding": [RefinementType.BRAND],
            "physical": [RefinementType.SIZE, RefinementType.MATERIAL],
            "classification": [RefinementType.CATEGORY],
            "contextual": [RefinementType.OCCASION],
            "temporal": [RefinementType.SEASON],
            "functional": [RefinementType.FEATURE],
            "numerical": [RefinementType.QUANTITY],
            "interactive": [RefinementType.CONVERSATIONAL],
        }

        return category_map.get(category.lower(), [])

    def get_priority_levels(self) -> List[RefinementPriority]:
        """
        Get all priority levels.

        Returns:
            List of all priority levels
        """
        return list(RefinementPriority)

    def compare_refinements(
        self, suggestion1: RefinementSuggestion, suggestion2: RefinementSuggestion
    ) -> int:
        """
        Compare two refinement suggestions.

        Args:
            suggestion1: First refinement suggestion
            suggestion2: Second refinement suggestion

        Returns:
            -1 if suggestion1 < suggestion2, 0 if equal, 1 if suggestion1 > suggestion2
        """
        # Compare by priority first
        priority_order = {
            RefinementPriority.HIGH: 3,
            RefinementPriority.MEDIUM: 2,
            RefinementPriority.LOW: 1,
        }

        priority1 = priority_order.get(suggestion1.priority, 0)
        priority2 = priority_order.get(suggestion2.priority, 0)

        if priority1 != priority2:
            return priority1 - priority2

        # If priorities are equal, compare by confidence
        if suggestion1.confidence != suggestion2.confidence:
            return 1 if suggestion1.confidence > suggestion2.confidence else -1

        # If confidence is equal, compare by type
        return 0 if suggestion1.type == suggestion2.type else 1
