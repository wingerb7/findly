#!/usr/bin/env python3
"""
Refinement Agent Module - Backward Compatibility Layer

This module provides backward compatibility for the old refinement_agent interface.
It now uses the new modular refinement structure under the hood.
"""

import logging
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional

from .refinement.refinement_behavior import RefinementBehaviorAnalyzer
from .refinement.refinement_context import RefinementContextAnalyzer
from .refinement.refinement_templates import RefinementTemplateManager
from .refinement.refinement_types import (
    RefinementContext,
    RefinementPriority,
    RefinementResponse,
    RefinementSuggestion,
    RefinementType,
)

logger = logging.getLogger(__name__)


@dataclass
class RefinementResult:
    """Refinement result data structure for backward compatibility."""

    refinements: List[RefinementSuggestion]
    context: RefinementContext
    confidence: float
    metadata: Dict[str, Any]


class ConversationalRefinementAgent:
    """
    Conversational Refinement Agent - Backward Compatibility Class

    This class provides backward compatibility for the old ConversationalRefinementAgent interface.
    It now uses the new modular refinement structure under the hood.
    """

    def __init__(self):
        """Initialize the conversational refinement agent."""
        try:
            self.behavior_analyzer = RefinementBehaviorAnalyzer()
            self.context_analyzer = RefinementContextAnalyzer()
            self.template_manager = RefinementTemplateManager()
            logger.info(
                "ConversationalRefinementAgent initialized (backward compatibility)"
            )
        except Exception as e:
            logger.error(f"Failed to initialize ConversationalRefinementAgent: {e}")
            self.behavior_analyzer = None
            self.context_analyzer = None
            self.template_manager = None

    def generate_refinements(
        self,
        query: str,
        results: List[Dict[str, Any]],
        user_context: Optional[Dict[str, Any]] = None,
        max_refinements: int = 5,
    ) -> RefinementResponse:
        """
        Generate refinements for the given query and results.

        Args:
            query: Search query
            results: Search results
            user_context: Optional user context
            max_refinements: Maximum number of refinements to generate

        Returns:
            RefinementResponse with suggestions and confidence
        """
        try:
            if not self.behavior_analyzer or not self.context_analyzer:
                return RefinementResponse(
                    query_id=str(uuid.uuid4()),
                    search_query=query,
                    refinements=[],
                    total_refinements=0,
                    primary_refinement=None,
                    confidence_score=0.0,
                    generated_at=datetime.now(),
                    metadata={},
                )

            # Build a minimal context from inputs
            context = self._build_context(
                query=query, results=results, user_context=user_context
            )

            # Analyze user behavior
            behavior = self.behavior_analyzer.analyze_user_behavior(context)
            context.user_behavior = behavior

            # Analyze context score
            context_score = self.context_analyzer.analyze_context(context)

            # Generate refinements using templates
            if self.template_manager:
                try:
                    refinements = self.template_manager.generate_refinements(
                        context, max_refinements=max_refinements
                    )
                except TypeError:
                    # Backward compatibility if signature differs
                    refinements = self.template_manager.generate_refinements(context)
                    refinements = refinements[:max_refinements]
            else:
                refinements = []

            primary = refinements[0] if refinements else None

            return RefinementResponse(
                query_id=str(uuid.uuid4()),
                search_query=query,
                refinements=refinements,
                total_refinements=len(refinements),
                primary_refinement=primary,
                confidence_score=getattr(context_score, "confidence", 0.0),
                generated_at=datetime.now(),
                metadata={
                    "behavior": behavior,
                    "scores": {"overall": getattr(context_score, "overall_score", 0.0)},
                },
            )

        except Exception as e:
            logger.error(f"Error generating refinements: {e}")
            return RefinementResponse(
                query_id=str(uuid.uuid4()),
                search_query=query,
                refinements=[],
                total_refinements=0,
                primary_refinement=None,
                confidence_score=0.0,
                generated_at=datetime.now(),
                metadata={"error": str(e)},
            )

    def analyze_refinement_context(
        self,
        query: str,
        results: List[Dict[str, Any]],
        user_context: Optional[Dict[str, Any]] = None,
    ) -> RefinementContext:
        """
        Analyze refinement context for the given query and results.

        Args:
            query: Search query
            results: Search results
            user_context: Optional user context

        Returns:
            Refinement context
        """
        try:
            if not self.context_analyzer:
                # Return minimal context
                return self._build_context(query, results, user_context)

            context = self._build_context(query, results, user_context)
            if self.behavior_analyzer:
                context.user_behavior = self.behavior_analyzer.analyze_user_behavior(
                    context
                )
            return context

        except Exception as e:
            logger.error(f"Error analyzing refinement context: {e}")
            return RefinementContext()

    def get_refinement_templates(self) -> List[Dict[str, Any]]:
        """
        Get available refinement templates.

        Returns:
            List of refinement templates
        """
        try:
            if not self.template_manager:
                return []

            return self.template_manager.get_templates()

        except Exception as e:
            logger.error(f"Error getting refinement templates: {e}")
            return []

    def get_refinement_statistics(self) -> Dict[str, Any]:
        """Return simple statistics for refinements/templates (backward-compat for tests)."""
        try:
            stats = {"generated": 0}
            if self.template_manager:
                stats.update(self.template_manager.get_template_statistics())
            return stats
        except Exception as e:
            logger.error(f"Error getting refinement statistics: {e}")
            return {"generated": 0}

    def apply_refinement(
        self, refinement: RefinementSuggestion, current_results: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Apply a refinement to current results.

        Args:
            refinement: Refinement suggestion to apply
            current_results: Current search results

        Returns:
            Modified search results
        """
        try:
            # This would be implemented based on the refinement type
            # For now, return the original results
            return current_results

        except Exception as e:
            logger.error(f"Error applying refinement: {e}")
            return current_results

    # Backward compatibility functions

    def _build_context(
        self,
        query: str,
        results: List[Dict[str, Any]],
        user_context: Optional[Dict[str, Any]],
    ) -> RefinementContext:
        """Build a minimal RefinementContext from inputs for analyzers that expect it."""
        # Provide safe defaults
        return RefinementContext(
            search_query=query or "",
            result_count=len(results or []),
            avg_price=0.0,
            price_range={"min": 0.0, "max": 0.0},
            categories=[],
            brands=[],
            colors=[],
            materials=[],
            user_behavior=user_context or {},
        )


def generate_refinements(
    query: str,
    results: List[Dict[str, Any]],
    user_context: Optional[Dict[str, Any]] = None,
    max_refinements: int = 5,
) -> RefinementResponse:
    """
    Generate refinements for the given query and results.

    Args:
        query: Search query
        results: Search results
        user_context: Optional user context
        max_refinements: Maximum number of refinements to generate

    Returns:
        RefinementResponse with suggestions and confidence
    """
    agent = ConversationalRefinementAgent()
    return agent.generate_refinements(query, results, user_context, max_refinements)


def analyze_refinement_context(
    query: str,
    results: List[Dict[str, Any]],
    user_context: Optional[Dict[str, Any]] = None,
) -> RefinementContext:
    """
    Analyze refinement context for the given query and results.

    Args:
        query: Search query
        results: Search results
        user_context: Optional user context

    Returns:
        Refinement context
    """
    agent = ConversationalRefinementAgent()
    return agent.analyze_refinement_context(query, results, user_context)


# Export the main class for advanced usage
__all__ = [
    "ConversationalRefinementAgent",
    "RefinementResult",
    "generate_refinements",
    "analyze_refinement_context",
]
