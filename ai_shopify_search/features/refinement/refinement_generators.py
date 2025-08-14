#!/usr/bin/env python3
"""
Refinement Generators Module

This module provides the core refinement generation functionality.
It contains specialized generators for different types of refinements
and orchestrates the generation process.
"""

import logging
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional

from .refinement_behavior import RefinementBehaviorAnalyzer
from .refinement_context import RefinementContextAnalyzer
from .refinement_templates import RefinementTemplateManager
from .refinement_types import (
    RefinementContext,
    RefinementPriority,
    RefinementResponse,
    RefinementSuggestion,
    RefinementType,
)

logger = logging.getLogger(__name__)

# Constants
MAX_REFINEMENTS_PER_TYPE = 3
MAX_TOTAL_REFINEMENTS = 10
DEFAULT_CONFIDENCE_BASE = 0.8
DEFAULT_CONFIDENCE_FALLBACK = 0.5


@dataclass
class GenerationConfig:
    """Configuration for refinement generation"""

    max_refinements_per_type: int = MAX_REFINEMENTS_PER_TYPE
    max_total_refinements: int = MAX_TOTAL_REFINEMENTS
    confidence_base: float = DEFAULT_CONFIDENCE_BASE
    confidence_fallback: float = DEFAULT_CONFIDENCE_FALLBACK
    enable_behavior_analysis: bool = True
    enable_context_analysis: bool = True


class RefinementGenerator:
    """
    Core refinement generator that orchestrates the generation process.

    This class coordinates the generation of different types of refinements
    using specialized generators and provides a unified interface.
    """

    def __init__(self, config: Optional[GenerationConfig] = None):
        """
        Initialize the refinement generator.

        Args:
            config: Configuration for refinement generation
        """
        self.config = config or GenerationConfig()
        self.behavior_analyzer = RefinementBehaviorAnalyzer()
        self.context_analyzer = RefinementContextAnalyzer()
        self.template_manager = RefinementTemplateManager()

        # Initialize specialized generators
        self.price_generator = PriceRefinementGenerator(self.config)
        self.quantity_generator = QuantityRefinementGenerator(self.config)
        self.conversational_generator = ConversationalRefinementGenerator(self.config)
        self.style_generator = StyleRefinementGenerator(self.config)
        self.brand_generator = BrandRefinementGenerator(self.config)
        self.color_generator = ColorRefinementGenerator(self.config)
        self.category_generator = CategoryRefinementGenerator(self.config)
        self.occasion_generator = OccasionRefinementGenerator(self.config)
        self.material_generator = MaterialRefinementGenerator(self.config)

        logger.info("Initialized RefinementGenerator")

    def generate_refinements(self, context: RefinementContext) -> RefinementResponse:
        """
        Generate context-aware refinement suggestions.

        Args:
            context: Refinement context containing search information

        Returns:
            RefinementResponse with generated refinements
        """
        try:
            query_id = str(uuid.uuid4())
            refinements = []

            # Analyze context and user behavior
            behavior_analysis = {}
            context_score = None

            if self.config.enable_behavior_analysis:
                behavior_analysis = self.behavior_analyzer.analyze_user_behavior(
                    context
                )

            if self.config.enable_context_analysis:
                context_score = self.context_analyzer.analyze_context(context)

            # Generate refinements using specialized generators
            refinements.extend(
                self.price_generator.generate(context, behavior_analysis)
            )
            refinements.extend(
                self.quantity_generator.generate(context, behavior_analysis)
            )
            refinements.extend(
                self.conversational_generator.generate(context, behavior_analysis)
            )
            refinements.extend(
                self.style_generator.generate(context, behavior_analysis)
            )
            refinements.extend(self.brand_generator.generate(context))
            refinements.extend(self.color_generator.generate(context))
            refinements.extend(self.category_generator.generate(context))
            refinements.extend(self.occasion_generator.generate(context))
            refinements.extend(self.material_generator.generate(context))

            # Sort by confidence and priority
            refinements.sort(
                key=lambda x: (x.confidence, x.priority.value), reverse=True
            )

            # Limit to top refinements
            top_refinements = refinements[: self.config.max_total_refinements]

            # Calculate overall confidence
            confidence_score = (
                sum(r.confidence for r in top_refinements) / len(top_refinements)
                if top_refinements
                else 0.0
            )

            # Determine primary refinement
            primary_refinement = top_refinements[0] if top_refinements else None

            return RefinementResponse(
                query_id=query_id,
                search_query=context.search_query,
                refinements=top_refinements,
                total_refinements=len(top_refinements),
                primary_refinement=primary_refinement,
                confidence_score=confidence_score,
                generated_at=datetime.now(),
                metadata={
                    "behavior_analysis": behavior_analysis,
                    "context_score": (
                        context_score.overall_score if context_score else 0.0
                    ),
                    "total_generated": len(refinements),
                    "config": {
                        "max_refinements_per_type": self.config.max_refinements_per_type,
                        "max_total_refinements": self.config.max_total_refinements,
                    },
                },
            )

        except Exception as e:
            logger.error(f"Error generating refinements: {e}")
            return self._create_fallback_refinements(context)

    def _create_fallback_refinements(
        self, context: RefinementContext
    ) -> RefinementResponse:
        """
        Create fallback refinements when generation fails.

        Args:
            context: Refinement context

        Returns:
            RefinementResponse with fallback refinements
        """
        fallback_refinements = [
            RefinementSuggestion(
                refinement_id=str(uuid.uuid4()),
                type=RefinementType.CONVERSATIONAL,
                title="Try a different search",
                description="Modify your search terms to find more results",
                action="search",
                confidence=self.config.confidence_fallback,
                priority=RefinementPriority.MEDIUM,
                metadata={"fallback": True},
            )
        ]

        return RefinementResponse(
            query_id=str(uuid.uuid4()),
            search_query=context.search_query,
            refinements=fallback_refinements,
            total_refinements=len(fallback_refinements),
            primary_refinement=fallback_refinements[0],
            confidence_score=self.config.confidence_fallback,
            generated_at=datetime.now(),
            metadata={"fallback": True},
        )


class BaseRefinementGenerator:
    """
    Base class for specialized refinement generators.

    Provides common functionality and interface for all refinement generators.
    """

    def __init__(self, config: GenerationConfig):
        """
        Initialize the base generator.

        Args:
            config: Generation configuration
        """
        self.config = config
        self.template_manager = RefinementTemplateManager()

    def generate(
        self, context: RefinementContext, behavior: Optional[Dict[str, float]] = None
    ) -> List[RefinementSuggestion]:
        """
        Generate refinements for this type.

        Args:
            context: Refinement context
            behavior: User behavior analysis (optional)

        Returns:
            List of refinement suggestions
        """
        raise NotImplementedError("Subclasses must implement generate method")

    def _create_refinement_suggestion(
        self,
        refinement_type: RefinementType,
        template: Dict[str, Any],
        priority: RefinementPriority = RefinementPriority.MEDIUM,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> RefinementSuggestion:
        """
        Create a refinement suggestion from a template.

        Args:
            refinement_type: Type of refinement
            template: Template data
            priority: Priority level
            metadata: Additional metadata

        Returns:
            RefinementSuggestion object
        """
        return RefinementSuggestion(
            refinement_id=str(uuid.uuid4()),
            type=refinement_type,
            title=template.get("title", ""),
            description=template.get("description", ""),
            action=template.get("action", ""),
            confidence=template.get("confidence_base", self.config.confidence_base),
            priority=priority,
            metadata=metadata or {},
        )


class PriceRefinementGenerator(BaseRefinementGenerator):
    """Generator for price-related refinements."""

    def generate(
        self, context: RefinementContext, behavior: Optional[Dict[str, float]] = None
    ) -> List[RefinementSuggestion]:
        """Generate price-related refinements."""
        refinements = []

        try:
            templates = self.template_manager.get_templates_for_type("price")
            if not templates:
                return refinements

            # Check if price-sensitive behavior detected
            if (
                behavior
                and behavior.get("price_sensitive", 0) > 0.5
                and context.avg_price > 50
            ):
                template = templates[0] if templates else {}
                refinements.append(
                    self._create_refinement_suggestion(
                        RefinementType.PRICE,
                        template,
                        RefinementPriority.HIGH,
                        {
                            "price_sensitive": True,
                            "current_avg_price": context.avg_price,
                        },
                    )
                )

            # Suggest premium options for high-value searches
            if context.avg_price > 200 and len(templates) > 1:
                template = templates[1]
                refinements.append(
                    self._create_refinement_suggestion(
                        RefinementType.PRICE,
                        template,
                        RefinementPriority.MEDIUM,
                        {
                            "premium_target": True,
                            "current_avg_price": context.avg_price,
                        },
                    )
                )

            # Suggest price comparison for multiple results
            if context.result_count > 5 and len(templates) > 2:
                template = templates[2]
                refinements.append(
                    self._create_refinement_suggestion(
                        RefinementType.PRICE,
                        template,
                        RefinementPriority.MEDIUM,
                        {"result_count": context.result_count},
                    )
                )

        except Exception as e:
            logger.error(f"Error generating price refinements: {e}")

        return refinements[: self.config.max_refinements_per_type]


class QuantityRefinementGenerator(BaseRefinementGenerator):
    """Generator for quantity-related refinements."""

    def generate(
        self, context: RefinementContext, behavior: Optional[Dict[str, float]] = None
    ) -> List[RefinementSuggestion]:
        """Generate quantity-related refinements."""
        refinements = []

        try:
            templates = self.template_manager.get_templates_for_type("quantity")
            if not templates:
                return refinements

            # Check if quantity-seeking behavior detected
            quantity_seeker = behavior and behavior.get("quantity_seeker", 0) > 0.5

            if quantity_seeker:
                template = templates[0] if templates else {}
                refinements.append(
                    self._create_refinement_suggestion(
                        RefinementType.QUANTITY,
                        template,
                        RefinementPriority.MEDIUM,
                        {"quantity_seeker": True},
                    )
                )

        except Exception as e:
            logger.error(f"Error generating quantity refinements: {e}")

        return refinements[: self.config.max_refinements_per_type]


class ConversationalRefinementGenerator(BaseRefinementGenerator):
    """Generator for conversational refinements."""

    def generate(
        self, context: RefinementContext, behavior: Optional[Dict[str, float]] = None
    ) -> List[RefinementSuggestion]:
        """Generate conversational refinements."""
        refinements = []

        try:
            templates = self.template_manager.get_templates_for_type("conversational")
            if not templates:
                return refinements

            # Check if conversational behavior detected
            conversational = behavior and (
                behavior.get("specific_seeker", 0) > 0.5
                or behavior.get("conversational", 0) > 0.5
            )

            if conversational:
                template = templates[0] if templates else {}
                refinements.append(
                    self._create_refinement_suggestion(
                        RefinementType.CONVERSATIONAL,
                        template,
                        RefinementPriority.MEDIUM,
                        {"conversational": True},
                    )
                )

        except Exception as e:
            logger.error(f"Error generating conversational refinements: {e}")

        return refinements[: self.config.max_refinements_per_type]


class StyleRefinementGenerator(BaseRefinementGenerator):
    """Generator for style-related refinements."""

    def generate(
        self, context: RefinementContext, behavior: Optional[Dict[str, float]] = None
    ) -> List[RefinementSuggestion]:
        """Generate style-related refinements."""
        refinements = []

        try:
            templates = self.template_manager.get_templates_for_type("style")
            if not templates:
                return refinements

            # Check style-focused behavior patterns
            style_focused = behavior and behavior.get("style_focused", 0) > 0.5
            casual_style = behavior and behavior.get("casual_style", 0) > 0.5

            if style_focused and templates:
                template = templates[0]
                refinements.append(
                    self._create_refinement_suggestion(
                        RefinementType.STYLE,
                        template,
                        RefinementPriority.MEDIUM,
                        {"style_focused": True},
                    )
                )

            if casual_style and len(templates) > 1:
                template = templates[1]
                refinements.append(
                    self._create_refinement_suggestion(
                        RefinementType.STYLE,
                        template,
                        RefinementPriority.MEDIUM,
                        {"casual_style": True},
                    )
                )

        except Exception as e:
            logger.error(f"Error generating style refinements: {e}")

        return refinements[: self.config.max_refinements_per_type]


class BrandRefinementGenerator(BaseRefinementGenerator):
    """Generator for brand-related refinements."""

    def generate(
        self, context: RefinementContext, behavior: Optional[Dict[str, float]] = None
    ) -> List[RefinementSuggestion]:
        """Generate brand-related refinements."""
        refinements = []

        try:
            templates = self.template_manager.get_templates_for_type("brand")
            if not templates or not context.brands:
                return refinements

            # Generate brand refinements for available brands
            for i, brand in enumerate(
                context.brands[: self.config.max_refinements_per_type]
            ):
                if i < len(templates):
                    template = templates[i]
                    refinements.append(
                        self._create_refinement_suggestion(
                            RefinementType.BRAND,
                            template,
                            RefinementPriority.MEDIUM,
                            {"brand": brand},
                        )
                    )

        except Exception as e:
            logger.error(f"Error generating brand refinements: {e}")

        return refinements[: self.config.max_refinements_per_type]


class ColorRefinementGenerator(BaseRefinementGenerator):
    """Generator for color-related refinements."""

    def generate(
        self, context: RefinementContext, behavior: Optional[Dict[str, float]] = None
    ) -> List[RefinementSuggestion]:
        """Generate color-related refinements."""
        refinements = []

        try:
            templates = self.template_manager.get_templates_for_type("color")
            if not templates or not context.colors:
                return refinements

            # Generate color refinements for available colors
            for i, color in enumerate(
                context.colors[: self.config.max_refinements_per_type]
            ):
                if i < len(templates):
                    template = templates[i]
                    refinements.append(
                        self._create_refinement_suggestion(
                            RefinementType.COLOR,
                            template,
                            RefinementPriority.MEDIUM,
                            {"color": color},
                        )
                    )

        except Exception as e:
            logger.error(f"Error generating color refinements: {e}")

        return refinements[: self.config.max_refinements_per_type]


class CategoryRefinementGenerator(BaseRefinementGenerator):
    """Generator for category-related refinements."""

    def generate(
        self, context: RefinementContext, behavior: Optional[Dict[str, float]] = None
    ) -> List[RefinementSuggestion]:
        """Generate category-related refinements."""
        refinements = []

        try:
            templates = self.template_manager.get_templates_for_type("category")
            if not templates or not context.categories:
                return refinements

            # Generate category refinements for available categories
            for i, category in enumerate(
                context.categories[: self.config.max_refinements_per_type]
            ):
                if i < len(templates):
                    template = templates[i]
                    refinements.append(
                        self._create_refinement_suggestion(
                            RefinementType.CATEGORY,
                            template,
                            RefinementPriority.MEDIUM,
                            {"category": category},
                        )
                    )

        except Exception as e:
            logger.error(f"Error generating category refinements: {e}")

        return refinements[: self.config.max_refinements_per_type]


class OccasionRefinementGenerator(BaseRefinementGenerator):
    """Generator for occasion-related refinements."""

    def generate(
        self, context: RefinementContext, behavior: Optional[Dict[str, float]] = None
    ) -> List[RefinementSuggestion]:
        """Generate occasion-related refinements."""
        refinements = []

        try:
            templates = self.template_manager.get_templates_for_type("occasion")
            if not templates:
                return refinements

            # Generate occasion refinements based on context
            for i, template in enumerate(
                templates[: self.config.max_refinements_per_type]
            ):
                refinements.append(
                    self._create_refinement_suggestion(
                        RefinementType.OCCASION,
                        template,
                        RefinementPriority.MEDIUM,
                        {"occasion_index": i},
                    )
                )

        except Exception as e:
            logger.error(f"Error generating occasion refinements: {e}")

        return refinements[: self.config.max_refinements_per_type]


class MaterialRefinementGenerator(BaseRefinementGenerator):
    """Generator for material-related refinements."""

    def generate(
        self, context: RefinementContext, behavior: Optional[Dict[str, float]] = None
    ) -> List[RefinementSuggestion]:
        """Generate material-related refinements."""
        refinements = []

        try:
            templates = self.template_manager.get_templates_for_type("material")
            if not templates or not context.materials:
                return refinements

            # Generate material refinements for available materials
            for i, material in enumerate(
                context.materials[: self.config.max_refinements_per_type]
            ):
                if i < len(templates):
                    template = templates[i]
                    refinements.append(
                        self._create_refinement_suggestion(
                            RefinementType.MATERIAL,
                            template,
                            RefinementPriority.MEDIUM,
                            {"material": material},
                        )
                    )

        except Exception as e:
            logger.error(f"Error generating material refinements: {e}")

        return refinements[: self.config.max_refinements_per_type]
