#!/usr/bin/env python3
"""
Services Package

Contains service classes for integrating various AI learning features into the API.
"""

from .analytics_service import AnalyticsService
from .baseline_generator_service import BaselineGeneratorService
from .cache_service import CacheService
from .facets_service import FacetsService
from .knowledge_base_service import KnowledgeBaseService
from .pattern_learning_service import PatternLearningService
from .search_orchestrator import SearchOrchestrator

# Core services
from .service_factory import ServiceFactory, get_service_factory
from .suggestion_service import SuggestionService

# AI feature services
from .transfer_learning_service import TransferLearningService

__all__ = [
    # Core services
    "ServiceFactory",
    "get_service_factory",
    "SearchOrchestrator",
    "CacheService",
    "AnalyticsService",
    "SuggestionService",
    # AI feature services
    "TransferLearningService",
    "KnowledgeBaseService",
    "BaselineGeneratorService",
    "PatternLearningService",
    "FacetsService",
]
