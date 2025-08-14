#!/usr/bin/env python3
"""
Knowledge Base Module

This module provides unified knowledge base functionality for the AI search system.
It includes store profile management, pattern analysis, intent matrix building,
benchmark history management, and transfer learning.
"""

from .benchmark_history_manager import BenchmarkHistoryManager
from .intent_matrix_builder import IntentMatrixBuilder
from .knowledge_base_orchestrator import KnowledgeBaseOrchestrator
from .pattern_analyzer import PatternAnalyzer, QueryPattern, TransferablePattern
from .store_profile_manager import StoreProfile, StoreProfileManager, StoreSimilarity

__all__ = [
    "StoreProfileManager",
    "StoreProfile",
    "StoreSimilarity",
    "PatternAnalyzer",
    "QueryPattern",
    "TransferablePattern",
    "IntentMatrixBuilder",
    "BenchmarkHistoryManager",
    "KnowledgeBaseOrchestrator",
]
