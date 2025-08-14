#!/usr/bin/env python3
"""
Core package for Findly AI Search.

Contains essential components:
- Configuration
- Database connections
- Cache management
- Analytics
- Rate limiting
- Metrics
- Embeddings
- Vector search utilities
- Search response building
"""

from .analytics_manager import analytics_manager
from .cache_manager import cache_manager
from .config import *
from .database import SessionLocal, engine, get_db
from .embeddings import generate_embedding
from .metrics import metrics_collector
from .models import (
    Base,
    BenchmarkHistoryModel,
    FacetUsage,
    IntentMatrixModel,
    PopularSearch,
    Product,
    QueryPatternModel,
    QuerySuggestion,
    SearchAnalytics,
    SearchClick,
    SearchCorrection,
    SearchPerformance,
    StoreBase,
    StoreProduct,
    StoreProfileModel,
)
from .rate_limiter import rate_limiter
from .search_response import SearchResponseBuilder
from .vector_search_utils import VectorSearchUtils

__all__ = [
    "get_db",
    "engine",
    "SessionLocal",
    "Base",
    "Product",
    "SearchAnalytics",
    "QuerySuggestion",
    "PopularSearch",
    "SearchCorrection",
    "SearchClick",
    "FacetUsage",
    "SearchPerformance",
    "StoreProfileModel",
    "QueryPatternModel",
    "IntentMatrixModel",
    "BenchmarkHistoryModel",
    "StoreBase",
    "StoreProduct",
    "cache_manager",
    "analytics_manager",
    "rate_limiter",
    "metrics_collector",
    "generate_embedding",
    "VectorSearchUtils",
    "SearchResponseBuilder",
]
