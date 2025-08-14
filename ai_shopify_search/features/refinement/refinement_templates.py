#!/usr/bin/env python3
"""
Refinement Templates Module

This module provides refinement template loading and management functionality.
Extracted from refinement_agent.py for better modularity.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Constants
DEFAULT_TEMPLATE_PATH = "templates/refinements"
MAX_TEMPLATES_PER_TYPE = 10


class RefinementTemplateManager:
    """
    Manager for refinement templates.

    Provides template loading and management functionality.
    """

    def __init__(self, template_path: str = DEFAULT_TEMPLATE_PATH):
        """
        Initialize the refinement template manager.

        Args:
            template_path: Path to template directory
        """
        self.template_path = Path(template_path)
        self.templates_cache: Dict[str, List[Dict[str, Any]]] = {}
        self.context_patterns_cache: Dict[str, Dict[str, Any]] = {}

        logger.info(f"Initialized RefinementTemplateManager with path: {template_path}")

    def load_all_templates(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Load all refinement templates.

        Returns:
            Dictionary of templates by type
        """
        try:
            templates = {}

            # Load templates for each type
            template_types = [
                "price",
                "quantity",
                "conversational",
                "style",
                "brand",
                "color",
                "category",
                "occasion",
                "material",
            ]

            for template_type in template_types:
                templates[template_type] = self._load_templates_for_type(template_type)

            self.templates_cache = templates
            logger.info(f"Loaded {sum(len(t) for t in templates.values())} templates")

            return templates

        except Exception as e:
            logger.error(f"Failed to load all templates: {e}")
            return {}

    def _load_templates_for_type(self, template_type: str) -> List[Dict[str, Any]]:
        """
        Load templates for a specific type.

        Args:
            template_type: Type of templates to load

        Returns:
            List of templates
        """
        try:
            # Check cache first
            if template_type in self.templates_cache:
                return self.templates_cache[template_type]

            # Load from file or generate default templates
            templates = self._load_templates_from_file(template_type)
            if not templates:
                templates = self._generate_default_templates(template_type)

            # Cache the templates
            self.templates_cache[template_type] = templates

            logger.debug(f"Loaded {len(templates)} templates for type: {template_type}")
            return templates

        except Exception as e:
            logger.error(f"Failed to load templates for type {template_type}: {e}")
            return []

    def _load_templates_from_file(self, template_type: str) -> List[Dict[str, Any]]:
        """
        Load templates from file.

        Args:
            template_type: Type of templates to load

        Returns:
            List of templates
        """
        try:
            template_file = self.template_path / f"{template_type}_templates.json"

            if not template_file.exists():
                logger.debug(f"Template file not found: {template_file}")
                return []

            with open(template_file, "r", encoding="utf-8") as f:
                templates = json.load(f)

            if isinstance(templates, list):
                return templates
            elif isinstance(templates, dict) and "templates" in templates:
                return templates["templates"]
            else:
                logger.warning(f"Invalid template format in {template_file}")
                return []

        except Exception as e:
            logger.error(f"Failed to load templates from file for {template_type}: {e}")
            return []

    def _generate_default_templates(self, template_type: str) -> List[Dict[str, Any]]:
        """
        Generate default templates for a type.

        Args:
            template_type: Type of templates to generate

        Returns:
            List of default templates
        """
        default_templates = {
            "price": self._generate_price_templates(),
            "quantity": self._generate_quantity_templates(),
            "conversational": self._generate_conversational_templates(),
            "style": self._generate_style_templates(),
            "brand": self._generate_brand_templates(),
            "color": self._generate_color_templates(),
            "category": self._generate_category_templates(),
            "occasion": self._generate_occasion_templates(),
            "material": self._generate_material_templates(),
        }

        return default_templates.get(template_type, [])

    def _generate_price_templates(self) -> List[Dict[str, Any]]:
        """Generate default price templates."""
        return [
            {
                "title": "Under €50",
                "description": "Find products under €50",
                "action": "filter_price_max:50",
                "confidence": 0.8,
                "priority": "medium",
            },
            {
                "title": "€50 - €100",
                "description": "Find products between €50 and €100",
                "action": "filter_price_range:50-100",
                "confidence": 0.7,
                "priority": "medium",
            },
            {
                "title": "Over €100",
                "description": "Find products over €100",
                "action": "filter_price_min:100",
                "confidence": 0.6,
                "priority": "low",
            },
        ]

    def _generate_quantity_templates(self) -> List[Dict[str, Any]]:
        """Generate default quantity templates."""
        return [
            {
                "title": "Single item",
                "description": "Find single items",
                "action": "filter_quantity:1",
                "confidence": 0.8,
                "priority": "medium",
            },
            {
                "title": "Multiple items",
                "description": "Find items available in multiple quantities",
                "action": "filter_quantity_min:2",
                "confidence": 0.7,
                "priority": "medium",
            },
        ]

    def _generate_conversational_templates(self) -> List[Dict[str, Any]]:
        """Generate default conversational templates."""
        return [
            {
                "title": "Show me more like this",
                "description": "Find similar products",
                "action": "similar_products",
                "confidence": 0.9,
                "priority": "high",
            },
            {
                "title": "What else do you have?",
                "description": "Explore more options",
                "action": "explore_more",
                "confidence": 0.8,
                "priority": "medium",
            },
        ]

    def _generate_style_templates(self) -> List[Dict[str, Any]]:
        """Generate default style templates."""
        return [
            {
                "title": "Casual",
                "description": "Find casual style items",
                "action": "filter_style:casual",
                "confidence": 0.8,
                "priority": "medium",
            },
            {
                "title": "Formal",
                "description": "Find formal style items",
                "action": "filter_style:formal",
                "confidence": 0.8,
                "priority": "medium",
            },
            {
                "title": "Sporty",
                "description": "Find sporty style items",
                "action": "filter_style:sporty",
                "confidence": 0.7,
                "priority": "medium",
            },
        ]

    def _generate_brand_templates(self) -> List[Dict[str, Any]]:
        """Generate default brand templates."""
        return [
            {
                "title": "Popular brands",
                "description": "Find popular brand items",
                "action": "filter_brand_popular",
                "confidence": 0.7,
                "priority": "medium",
            },
            {
                "title": "Luxury brands",
                "description": "Find luxury brand items",
                "action": "filter_brand_luxury",
                "confidence": 0.6,
                "priority": "low",
            },
        ]

    def _generate_color_templates(self) -> List[Dict[str, Any]]:
        """Generate default color templates."""
        return [
            {
                "title": "Black",
                "description": "Find black items",
                "action": "filter_color:black",
                "confidence": 0.8,
                "priority": "medium",
            },
            {
                "title": "White",
                "description": "Find white items",
                "action": "filter_color:white",
                "confidence": 0.8,
                "priority": "medium",
            },
            {
                "title": "Blue",
                "description": "Find blue items",
                "action": "filter_color:blue",
                "confidence": 0.7,
                "priority": "medium",
            },
        ]

    def _generate_category_templates(self) -> List[Dict[str, Any]]:
        """Generate default category templates."""
        return [
            {
                "title": "Clothing",
                "description": "Find clothing items",
                "action": "filter_category:clothing",
                "confidence": 0.8,
                "priority": "medium",
            },
            {
                "title": "Accessories",
                "description": "Find accessory items",
                "action": "filter_category:accessories",
                "confidence": 0.7,
                "priority": "medium",
            },
        ]

    def _generate_occasion_templates(self) -> List[Dict[str, Any]]:
        """Generate default occasion templates."""
        return [
            {
                "title": "Work",
                "description": "Find work-appropriate items",
                "action": "filter_occasion:work",
                "confidence": 0.8,
                "priority": "medium",
            },
            {
                "title": "Casual",
                "description": "Find casual occasion items",
                "action": "filter_occasion:casual",
                "confidence": 0.7,
                "priority": "medium",
            },
        ]

    def _generate_material_templates(self) -> List[Dict[str, Any]]:
        """Generate default material templates."""
        return [
            {
                "title": "Cotton",
                "description": "Find cotton items",
                "action": "filter_material:cotton",
                "confidence": 0.8,
                "priority": "medium",
            },
            {
                "title": "Leather",
                "description": "Find leather items",
                "action": "filter_material:leather",
                "confidence": 0.7,
                "priority": "medium",
            },
        ]

    def load_context_patterns(self) -> Dict[str, Dict[str, Any]]:
        """
        Load context patterns for refinement generation.

        Returns:
            Dictionary of context patterns
        """
        try:
            if self.context_patterns_cache:
                return self.context_patterns_cache

            patterns = self._load_patterns_from_file()
            if not patterns:
                patterns = self._generate_default_patterns()

            self.context_patterns_cache = patterns
            logger.info(f"Loaded {len(patterns)} context patterns")

            return patterns

        except Exception as e:
            logger.error(f"Failed to load context patterns: {e}")
            return {}

    def _load_patterns_from_file(self) -> Dict[str, Dict[str, Any]]:
        """
        Load patterns from file.

        Returns:
            Dictionary of patterns
        """
        try:
            patterns_file = self.template_path / "context_patterns.json"

            if not patterns_file.exists():
                logger.debug(f"Patterns file not found: {patterns_file}")
                return {}

            with open(patterns_file, "r", encoding="utf-8") as f:
                patterns = json.load(f)

            return patterns if isinstance(patterns, dict) else {}

        except Exception as e:
            logger.error(f"Failed to load patterns from file: {e}")
            return {}

    def _generate_default_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Generate default context patterns."""
        return {
            "price_sensitive": {
                "keywords": ["cheap", "affordable", "budget", "price", "cost"],
                "weight": 0.8,
                "priority": "high",
            },
            "brand_conscious": {
                "keywords": ["brand", "designer", "luxury", "premium"],
                "weight": 0.6,
                "priority": "medium",
            },
            "style_focused": {
                "keywords": ["style", "fashion", "trendy", "modern"],
                "weight": 0.7,
                "priority": "medium",
            },
            "budget_conscious": {
                "keywords": ["budget", "economical", "value", "deal"],
                "weight": 0.9,
                "priority": "high",
            },
        }

    # Backward-compat: simple generator that maps templates to suggestions
    def generate_refinements(self, context: Any, max_refinements: int = 5) -> List[Any]:
        """Generate naive refinements from default templates (no ML, for tests)."""
        try:
            from .refinement_types import (
                RefinementPriority,
                RefinementType,
                RefinementTypeManager,
            )

            tm = RefinementTypeManager()
            suggestions: List[Any] = []
            # Collect a small set from a few types
            for tname in ["price", "conversational", "brand", "style"]:
                for tpl in self._load_templates_for_type(tname)[:2]:
                    try:
                        priority = (
                            tm.get_priority_by_name(tpl.get("priority", "medium"))
                            or RefinementPriority.MEDIUM
                        )
                        rtype = (
                            tm.get_refinement_type_by_name(tname)
                            or RefinementType.CONVERSATIONAL
                        )
                        suggestions.append(
                            tm.create_refinement_suggestion(
                                refinement_type=rtype,
                                title=tpl.get("title", tname.title()),
                                description=tpl.get(
                                    "description", "Suggested refinement"
                                ),
                                action=tpl.get("action", f"action:{tname}"),
                                priority=priority,
                                metadata={"source": "templates"},
                            )
                        )
                    except Exception:
                        continue
            return suggestions[:max_refinements]
        except Exception:
            return []

    def get_templates_for_type(self, template_type: str) -> List[Dict[str, Any]]:
        """
        Get templates for a specific type.

        Args:
            template_type: Type of templates to get

        Returns:
            List of templates
        """
        return self._load_templates_for_type(template_type)

    def get_template_by_id(
        self, template_type: str, template_id: str
    ) -> Optional[Dict[str, Any]]:
        """
        Get a specific template by ID.

        Args:
            template_type: Type of template
            template_id: ID of the template

        Returns:
            Template dictionary or None if not found
        """
        try:
            templates = self.get_templates_for_type(template_type)

            for template in templates:
                if template.get("id") == template_id:
                    return template

            return None

        except Exception as e:
            logger.error(f"Failed to get template by ID: {e}")
            return None

    def add_template(self, template_type: str, template: Dict[str, Any]) -> bool:
        """
        Add a new template.

        Args:
            template_type: Type of template
            template: Template dictionary

        Returns:
            True if successful, False otherwise
        """
        try:
            templates = self.get_templates_for_type(template_type)

            # Add template ID if not present
            if "id" not in template:
                import uuid

                template["id"] = str(uuid.uuid4())

            templates.append(template)

            # Update cache
            self.templates_cache[template_type] = templates

            logger.info(
                f"Added template for type {template_type}: {template.get('title', 'Unknown')}"
            )
            return True

        except Exception as e:
            logger.error(f"Failed to add template: {e}")
            return False

    def remove_template(self, template_type: str, template_id: str) -> bool:
        """
        Remove a template.

        Args:
            template_type: Type of template
            template_id: ID of the template to remove

        Returns:
            True if successful, False otherwise
        """
        try:
            templates = self.get_templates_for_type(template_type)

            # Find and remove template
            for i, template in enumerate(templates):
                if template.get("id") == template_id:
                    removed_template = templates.pop(i)

                    # Update cache
                    self.templates_cache[template_type] = templates

                    logger.info(
                        f"Removed template for type {template_type}: {removed_template.get('title', 'Unknown')}"
                    )
                    return True

            logger.warning(f"Template not found: {template_id}")
            return False

        except Exception as e:
            logger.error(f"Failed to remove template: {e}")
            return False

    def get_template_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about templates.

        Returns:
            Dictionary with template statistics
        """
        try:
            stats = {"total_templates": 0, "templates_by_type": {}, "total_types": 0}

            for template_type, templates in self.templates_cache.items():
                stats["templates_by_type"][template_type] = len(templates)
                stats["total_templates"] += len(templates)

            stats["total_types"] = len(self.templates_cache)

            return stats

        except Exception as e:
            logger.error(f"Failed to get template statistics: {e}")
            return {"total_templates": 0, "templates_by_type": {}, "total_types": 0}
