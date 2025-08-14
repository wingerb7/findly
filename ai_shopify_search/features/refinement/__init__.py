#!/usr/bin/env python3
"""
Refinement Module

This module provides refinement functionality for the AI search system.
It includes types, behavior analysis, context analysis, and templates.
"""

from .refinement_behavior import RefinementBehaviorAnalyzer, UserBehavior
from .refinement_context import ContextScore, RefinementContextAnalyzer
from .refinement_templates import RefinementTemplateManager
from .refinement_types import (
    RefinementContext,
    RefinementPriority,
    RefinementResponse,
    RefinementSuggestion,
    RefinementType,
    RefinementTypeManager,
)

__all__ = [
    # Types
    "RefinementType",
    "RefinementPriority",
    "RefinementSuggestion",
    "RefinementContext",
    "RefinementResponse",
    "RefinementTypeManager",
    # Behavior
    "UserBehavior",
    "RefinementBehaviorAnalyzer",
    # Context
    "ContextScore",
    "RefinementContextAnalyzer",
    # Templates
    "RefinementTemplateManager",
]
