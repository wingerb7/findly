#!/usr/bin/env python3
"""
Enhanced Benchmark Orchestrator Module

This module orchestrates all benchmark operations using the extracted modules.
Main entry point for enhanced benchmark functionality.
"""

import asyncio
import logging
import time
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional

from .automatic_relevance_scorer import AutomaticRelevanceScorer
from .benchmark_cache import BenchmarkCache

# Import extracted modules
from .benchmark_rate_limiter import BenchmarkRateLimiter
from .facet_filter_mapper import FacetFilterMapper
from .historical_trend_analyzer import HistoricalTrend, HistoricalTrendAnalyzer
from .query_analyzer import QueryAnalysis, QueryAnalyzer

logger = logging.getLogger(__name__)

# Constants
DEFAULT_BASE_URL = "http://localhost:8000"
DEFAULT_ENDPOINT = "/api/ai-search"
DEFAULT_LIMIT = 25
DEFAULT_MAX_QUERIES = 100
DEFAULT_BATCH_SIZE = 5


@dataclass
class EnhancedBenchmarkConfig:
    """Configuration for enhanced benchmark operations."""

    base_url: str = DEFAULT_BASE_URL
    endpoint: str = DEFAULT_ENDPOINT
    limit: int = DEFAULT_LIMIT
    max_queries: int = DEFAULT_MAX_QUERIES
    batch_size: int = DEFAULT_BATCH_SIZE
    store_id: Optional[str] = None
    headless: bool = False


@dataclass
class EnhancedBenchmarkResult:
    """Enhanced benchmark result with comprehensive metrics."""

    query: str
    score: float
    response_time: float
    result_count: int
    query_analysis: QueryAnalysis
    cache_hit: bool
    price_filter_applied: bool
    fallback_used: bool
    avg_price_top5: float
    price_coherence: float
    diversity_score: float
    category_coverage: float
    conversion_potential: float
    semantic_relevance: float
    contextual_relevance: float
    user_intent_alignment: float
    applied_filters: Dict[str, Any]
    generated_facets: Dict[str, Any]
    filter_effectiveness: float
    facet_relevance: float
    timestamp: datetime
    store_id: Optional[str] = None


class EnhancedBenchmarkOrchestrator:
    """
    Main orchestrator for enhanced benchmark operations.

    Coordinates all benchmark modules and provides a unified interface.
    """

    def __init__(self, config: Optional[EnhancedBenchmarkConfig] = None):
        """
        Initialize the enhanced benchmark orchestrator.

        Args:
            config: Configuration for benchmark operations
        """
        self.config = config or EnhancedBenchmarkConfig()

        # Initialize all modules
        self._initialize_modules()

        logger.info("Initialized EnhancedBenchmarkOrchestrator")

    def _initialize_modules(self):
        """Initialize all benchmark modules."""
        try:
            self.rate_limiter = BenchmarkRateLimiter()
            logger.debug("Initialized BenchmarkRateLimiter")
        except Exception as e:
            logger.warning(f"Failed to initialize BenchmarkRateLimiter: {e}")
            self.rate_limiter = None

        try:
            self.cache = BenchmarkCache()
            logger.debug("Initialized BenchmarkCache")
        except Exception as e:
            logger.warning(f"Failed to initialize BenchmarkCache: {e}")
            self.cache = None

        try:
            self.query_analyzer = QueryAnalyzer()
            logger.debug("Initialized QueryAnalyzer")
        except Exception as e:
            logger.warning(f"Failed to initialize QueryAnalyzer: {e}")
            self.query_analyzer = None

        try:
            self.trend_analyzer = HistoricalTrendAnalyzer()
            logger.debug("Initialized HistoricalTrendAnalyzer")
        except Exception as e:
            logger.warning(f"Failed to initialize HistoricalTrendAnalyzer: {e}")
            self.trend_analyzer = None

        try:
            self.facet_mapper = FacetFilterMapper()
            logger.debug("Initialized FacetFilterMapper")
        except Exception as e:
            logger.warning(f"Failed to initialize FacetFilterMapper: {e}")
            self.facet_mapper = None

        try:
            self.relevance_scorer = AutomaticRelevanceScorer()
            logger.debug("Initialized AutomaticRelevanceScorer")
        except Exception as e:
            logger.warning(f"Failed to initialize AutomaticRelevanceScorer: {e}")
            self.relevance_scorer = None

    async def execute_search(
        self, query: str, endpoint: str = None, limit: int = None
    ) -> Dict[str, Any]:
        """
        Execute a search with comprehensive analysis.

        Args:
            query: Search query
            endpoint: API endpoint
            limit: Result limit

        Returns:
            Dictionary with search results and analysis
        """
        endpoint = endpoint or self.config.endpoint
        limit = limit or self.config.limit

        start_time = time.time()

        # Check cache first
        cached_result = None
        if self.cache:
            cached_result = self.cache.get(query, endpoint)

        if cached_result:
            logger.debug(f"Cache hit for query: {query}")
            return {
                **cached_result,
                "cache_hit": True,
                "response_time": time.time() - start_time,
            }

        # Rate limiting
        if self.rate_limiter:
            await self.rate_limiter.wait_if_needed()

        # Execute search (placeholder - would integrate with actual search service)
        search_result = await self._perform_search(query, endpoint, limit)

        # Cache the result
        if self.cache:
            self.cache.set(query, endpoint, search_result)

        search_result["cache_hit"] = False
        search_result["response_time"] = time.time() - start_time

        return search_result

    async def _perform_search(
        self, query: str, endpoint: str, limit: int
    ) -> Dict[str, Any]:
        """
        Perform the actual search operation.

        Args:
            query: Search query
            endpoint: API endpoint
            limit: Result limit

        Returns:
            Search result dictionary
        """
        # This would integrate with the actual search service
        # For now, return a mock result
        return {
            "query": query,
            "results": [],
            "result_count": 0,
            "total_count": 0,
            "endpoint": endpoint,
            "limit": limit,
        }

    async def benchmark_query(
        self, query: str, endpoint: str = None
    ) -> EnhancedBenchmarkResult:
        """
        Run comprehensive benchmark for a single query.

        Args:
            query: Search query
            endpoint: API endpoint

        Returns:
            EnhancedBenchmarkResult object
        """
        endpoint = endpoint or self.config.endpoint

        # Analyze query
        query_analysis = None
        if self.query_analyzer:
            query_analysis = self.query_analyzer.analyze_query(query)

        # Execute search
        search_result = await self.execute_search(query, endpoint)

        # Extract results
        results = search_result.get("results", [])

        # Calculate metrics
        metrics = self._calculate_metrics(results, query_analysis)

        # Map facets and filters
        facet_mapping = {}
        if self.facet_mapper:
            facet_mapping = self.facet_mapper.map_query_to_facets(
                query_analysis, search_result
            )

        # Calculate relevance scores
        relevance_scores = {}
        if self.relevance_scorer:
            relevance_scores = self.relevance_scorer.get_relevance_summary(
                results, query_analysis
            )

        # Create benchmark result
        benchmark_result = EnhancedBenchmarkResult(
            query=query,
            score=metrics.get("overall_score", 0.0),
            response_time=search_result.get("response_time", 0.0),
            result_count=len(results),
            query_analysis=query_analysis,
            cache_hit=search_result.get("cache_hit", False),
            price_filter_applied=metrics.get("price_filter_applied", False),
            fallback_used=metrics.get("fallback_used", False),
            avg_price_top5=metrics.get("avg_price_top5", 0.0),
            price_coherence=metrics.get("price_coherence", 0.0),
            diversity_score=metrics.get("diversity_score", 0.0),
            category_coverage=metrics.get("category_coverage", 0.0),
            conversion_potential=metrics.get("conversion_potential", 0.0),
            semantic_relevance=relevance_scores.get("semantic_relevance", 0.0),
            contextual_relevance=relevance_scores.get("contextual_relevance", 0.0),
            user_intent_alignment=relevance_scores.get("user_intent_alignment", 0.0),
            applied_filters=facet_mapping.get("mapped_filters", {}),
            generated_facets=facet_mapping.get("mapped_facets", {}),
            filter_effectiveness=facet_mapping.get("filter_effectiveness", 0.0),
            facet_relevance=facet_mapping.get("facet_relevance", 0.0),
            timestamp=datetime.now(),
            store_id=self.config.store_id,
        )

        logger.info(
            f"Completed benchmark for query '{query}': score {benchmark_result.score:.2f}"
        )
        return benchmark_result

    def _calculate_metrics(
        self, results: List[Any], query_analysis: Optional[QueryAnalysis]
    ) -> Dict[str, Any]:
        """
        Calculate comprehensive metrics for results.

        Args:
            results: List of search results
            query_analysis: Query analysis object

        Returns:
            Dictionary with calculated metrics
        """
        metrics = {
            "overall_score": 0.0,
            "price_filter_applied": False,
            "fallback_used": False,
            "avg_price_top5": 0.0,
            "price_coherence": 0.0,
            "diversity_score": 0.0,
            "category_coverage": 0.0,
            "conversion_potential": 0.0,
        }

        if not results:
            return metrics

        # Calculate price metrics
        prices = [r.price for r in results if hasattr(r, "price") and r.price]
        if prices:
            top5_prices = sorted(prices)[:5]
            metrics["avg_price_top5"] = sum(top5_prices) / len(top5_prices)

            # Calculate price coherence
            if len(prices) > 1:
                mean_price = sum(prices) / len(prices)
                variance = sum((p - mean_price) ** 2 for p in prices) / len(prices)
                std_dev = variance**0.5
                if mean_price > 0:
                    cv = std_dev / mean_price
                    metrics["price_coherence"] = max(0.0, 1.0 - cv)

        # Calculate diversity score
        if self.relevance_scorer:
            metrics["diversity_score"] = (
                self.relevance_scorer._calculate_diversity_score(results)
            )

        # Calculate category coverage
        categories = set()
        for result in results:
            if hasattr(result, "tags") and result.tags:
                categories.update(result.tags)
        metrics["category_coverage"] = len(categories) / max(len(results), 1)

        # Calculate conversion potential (simplified)
        if prices:
            avg_price = sum(prices) / len(prices)
            # Higher potential for mid-range prices
            if 50 <= avg_price <= 200:
                metrics["conversion_potential"] = 0.8
            else:
                metrics["conversion_potential"] = 0.5

        # Calculate overall score
        metrics["overall_score"] = (
            metrics["price_coherence"] * 0.2
            + metrics["diversity_score"] * 0.3
            + metrics["category_coverage"] * 0.2
            + metrics["conversion_potential"] * 0.3
        )

        return metrics

    async def run_enhanced_benchmark(
        self, queries: List[str], results_file: str = None
    ) -> List[EnhancedBenchmarkResult]:
        """
        Run enhanced benchmark for multiple queries.

        Args:
            queries: List of queries to benchmark
            results_file: Optional file to save results

        Returns:
            List of EnhancedBenchmarkResult objects
        """
        results = []

        logger.info(f"Starting enhanced benchmark for {len(queries)} queries")

        for i, query in enumerate(queries, 1):
            try:
                logger.info(f"Processing query {i}/{len(queries)}: {query}")

                benchmark_result = await self.benchmark_query(query)
                results.append(benchmark_result)

                # Rate limiting between queries
                if self.rate_limiter and i < len(queries):
                    await asyncio.sleep(1.0)  # Simple delay

            except Exception as e:
                logger.error(f"Error benchmarking query '{query}': {e}")
                continue

        logger.info(f"Completed enhanced benchmark: {len(results)} successful results")

        # Save results if file specified
        if results_file:
            self._save_results(results, results_file)

        return results

    def _save_results(self, results: List[EnhancedBenchmarkResult], filename: str):
        """
        Save benchmark results to file.

        Args:
            results: List of benchmark results
            filename: Output filename
        """
        try:
            import json
            from datetime import datetime

            # Convert results to serializable format
            serializable_results = []
            for result in results:
                serializable_result = {
                    "query": result.query,
                    "score": result.score,
                    "response_time": result.response_time,
                    "result_count": result.result_count,
                    "cache_hit": result.cache_hit,
                    "price_coherence": result.price_coherence,
                    "diversity_score": result.diversity_score,
                    "category_coverage": result.category_coverage,
                    "conversion_potential": result.conversion_potential,
                    "semantic_relevance": result.semantic_relevance,
                    "contextual_relevance": result.contextual_relevance,
                    "user_intent_alignment": result.user_intent_alignment,
                    "timestamp": result.timestamp.isoformat(),
                    "store_id": result.store_id,
                }
                serializable_results.append(serializable_result)

            # Save to file
            with open(filename, "w") as f:
                json.dump(serializable_results, f, indent=2)

            logger.info(f"Saved {len(results)} benchmark results to {filename}")

        except Exception as e:
            logger.error(f"Error saving results to {filename}: {e}")

    def get_benchmark_summary(
        self, results: List[EnhancedBenchmarkResult]
    ) -> Dict[str, Any]:
        """
        Get a summary of benchmark results.

        Args:
            results: List of benchmark results

        Returns:
            Dictionary with benchmark summary
        """
        if not results:
            return {"total_queries": 0, "avg_score": 0.0}

        scores = [r.score for r in results]
        response_times = [r.response_time for r in results]

        summary = {
            "total_queries": len(results),
            "avg_score": round(sum(scores) / len(scores), 2),
            "min_score": round(min(scores), 2),
            "max_score": round(max(scores), 2),
            "avg_response_time": round(sum(response_times) / len(response_times), 2),
            "cache_hit_rate": round(
                sum(1 for r in results if r.cache_hit) / len(results), 2
            ),
            "avg_price_coherence": round(
                sum(r.price_coherence for r in results) / len(results), 2
            ),
            "avg_diversity_score": round(
                sum(r.diversity_score for r in results) / len(results), 2
            ),
            "avg_category_coverage": round(
                sum(r.category_coverage for r in results) / len(results), 2
            ),
            "avg_conversion_potential": round(
                sum(r.conversion_potential for r in results) / len(results), 2
            ),
        }

        return summary
