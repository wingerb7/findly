#!/usr/bin/env python3
"""
Enhanced Benchmark Search Module - Backward Compatibility Layer

This module provides backward compatibility for the old enhanced_benchmark_search interface.
It now uses the new modular benchmark structure under the hood.
"""

import logging
from typing import Any, Dict, List, Optional

from .benchmark import (
    AutomaticRelevanceScorer,
    BenchmarkCache,
    BenchmarkRateLimiter,
    EnhancedBenchmarkOrchestrator,
    FacetFilterMapper,
    HistoricalTrendAnalyzer,
    QueryAnalyzer,
)

logger = logging.getLogger(__name__)

# Initialize the orchestrator
_orchestrator = EnhancedBenchmarkOrchestrator()

# Backward compatibility constants
BENCHMARK_CONFIG = {
    "rate_limit": 100,
    "cache_ttl": 3600,
    "max_queries": 1000,
    "timeout": 30,
}


class EnhancedBenchmarkSearch:
    """
    Enhanced Benchmark Search - Backward Compatibility Class

    This class provides backward compatibility for the old EnhancedBenchmarkSearch interface.
    It now uses the new modular benchmark structure under the hood.
    """

    def __init__(self):
        """Initialize the enhanced benchmark search."""
        try:
            self.orchestrator = _orchestrator
            self.rate_limiter = BenchmarkRateLimiter()
            self.cache = BenchmarkCache()
            self.relevance_scorer = AutomaticRelevanceScorer()
            self.facet_mapper = FacetFilterMapper()
            self.trend_analyzer = HistoricalTrendAnalyzer()
            self.query_analyzer = QueryAnalyzer()
            logger.info("EnhancedBenchmarkSearch initialized (backward compatibility)")
        except Exception as e:
            logger.error(f"Failed to initialize EnhancedBenchmarkSearch: {e}")
            self.orchestrator = None
            self.rate_limiter = None
            self.cache = None
            self.relevance_scorer = None
            self.facet_mapper = None
            self.trend_analyzer = None
            self.query_analyzer = None

    def execute_search(self, query: str, **kwargs) -> Dict[str, Any]:
        """
        Execute a search with enhanced benchmarking.

        Args:
            query: Search query
            **kwargs: Additional search parameters

        Returns:
            Dictionary with search results and benchmark data
        """
        try:
            if not self.orchestrator:
                return {"error": "EnhancedBenchmarkSearch not available"}

            return self.orchestrator.execute_search(query, **kwargs)
        except Exception as e:
            logger.error(f"Error executing search: {e}")
            return {"error": str(e)}

    def benchmark_query(self, query: str, **kwargs) -> Dict[str, Any]:
        """
        Benchmark a single query.

        Args:
            query: Query to benchmark
            **kwargs: Additional benchmark parameters

        Returns:
            Dictionary with benchmark results
        """
        try:
            if not self.orchestrator:
                return {"error": "EnhancedBenchmarkSearch not available"}

            return self.orchestrator.benchmark_query(query, **kwargs)
        except Exception as e:
            logger.error(f"Error benchmarking query: {e}")
            return {"error": str(e)}

    def run_enhanced_benchmark(self, queries: List[str], **kwargs) -> Dict[str, Any]:
        """
        Run enhanced benchmark on multiple queries.

        Args:
            queries: List of queries to benchmark
            **kwargs: Additional benchmark parameters

        Returns:
            Dictionary with benchmark results
        """
        try:
            if not self.orchestrator:
                return {"error": "EnhancedBenchmarkSearch not available"}

            return self.orchestrator.run_enhanced_benchmark(queries, **kwargs)
        except Exception as e:
            logger.error(f"Error running enhanced benchmark: {e}")
            return {"error": str(e)}

    def get_benchmark_summary(self) -> Dict[str, Any]:
        """
        Get benchmark summary.

        Returns:
            Dictionary with benchmark summary
        """
        try:
            if not self.orchestrator:
                return {"error": "EnhancedBenchmarkSearch not available"}

            return self.orchestrator.get_benchmark_summary()
        except Exception as e:
            logger.error(f"Error getting benchmark summary: {e}")
            return {"error": str(e)}


# Backward compatibility functions
def execute_search(query: str, **kwargs) -> Dict[str, Any]:
    """
    Execute a search with enhanced benchmarking.

    Args:
        query: Search query
        **kwargs: Additional search parameters

    Returns:
        Dictionary with search results and benchmark data
    """
    return _orchestrator.execute_search(query, **kwargs)


def benchmark_query(query: str, **kwargs) -> Dict[str, Any]:
    """
    Benchmark a single query.

    Args:
        query: Query to benchmark
        **kwargs: Additional benchmark parameters

    Returns:
        Dictionary with benchmark results
    """
    return _orchestrator.benchmark_query(query, **kwargs)


def run_enhanced_benchmark(queries: List[str], **kwargs) -> Dict[str, Any]:
    """
    Run enhanced benchmark on multiple queries.

    Args:
        queries: List of queries to benchmark
        **kwargs: Additional benchmark parameters

    Returns:
        Dictionary with benchmark results
    """
    return _orchestrator.run_enhanced_benchmark(queries, **kwargs)


def get_benchmark_summary() -> Dict[str, Any]:
    """
    Get benchmark summary.

    Returns:
        Dictionary with benchmark summary
    """
    return _orchestrator.get_benchmark_summary()


# Export the main classes and constants for backward compatibility
__all__ = [
    "EnhancedBenchmarkSearch",
    "BenchmarkRateLimiter",
    "BenchmarkCache",
    "BENCHMARK_CONFIG",
    "execute_search",
    "benchmark_query",
    "run_enhanced_benchmark",
    "get_benchmark_summary",
]
