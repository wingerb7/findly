#!/usr/bin/env python3
"""
Features package for Findly AI Search.

Contains AI-powered features:
- Price intent detection
- Enhanced benchmarking
- Conversational refinements
- Transfer learning
- Store profiling
- Adaptive filters
- Knowledge base building
- Continuous benchmarking
- Refinement generators
- Conversational context management
- Fallback logic
- Search logging
- Agent interfaces
"""

from .adaptive_filters import (
    AdaptiveFilterOrchestrator,
    FilterStrategyManager,
    PerformanceAnalyzer,
)
from .agent_interfaces import AgentInterfaces
from .conversational_context import (
    ConversationAction,
    ConversationOrchestrator,
    ConversationState,
    FilterModifier,
    QueryInterpreter,
    SessionManager,
)
from .fallback_logic import FallbackLogic
from .knowledge_base import (
    KnowledgeBaseOrchestrator,
    PatternAnalyzer,
    StoreProfileManager,
)
from .price_intent import (
    GPTPriceAnalyzer,
    PriceFormatter,
    PriceIntentOrchestrator,
    PriceParser,
    PricePatternExtractor,
    PriceStatistics,
)
from .refinement.refinement_generators import GenerationConfig, RefinementGenerator
from .search_logging import SearchLogging

__all__ = [
    "PriceIntentOrchestrator",
    "PricePatternExtractor",
    "PriceParser",
    "GPTPriceAnalyzer",
    "PriceStatistics",
    "PriceFormatter",
    "RefinementGenerator",
    "GenerationConfig",
    "KnowledgeBaseOrchestrator",
    "StoreProfileManager",
    "PatternAnalyzer",
    "AdaptiveFilterOrchestrator",
    "FilterStrategyManager",
    "PerformanceAnalyzer",
    "ConversationOrchestrator",
    "ConversationState",
    "ConversationAction",
    "QueryInterpreter",
    "FilterModifier",
    "SessionManager",
    "FallbackLogic",
    "SearchLogging",
    "AgentInterfaces",
]
