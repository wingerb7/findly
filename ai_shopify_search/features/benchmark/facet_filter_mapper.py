#!/usr/bin/env python3
"""
Facet Filter Mapper Module

This module provides facet and filter mapping functionality for benchmark operations.
Extracted from enhanced_benchmark_search.py for better modularity.
"""

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Constants
DEFAULT_FILTER_EFFECTIVENESS_THRESHOLD = 0.7
DEFAULT_FACET_RELEVANCE_THRESHOLD = 0.6


@dataclass
class QueryFacetMapping:
    """Mapping between query patterns and successful filters/facets."""

    query_pattern: str
    intent_type: str
    successful_filters: Dict[str, Any]
    successful_facets: Dict[str, Any]
    filter_effectiveness: float  # How much filters improved results
    facet_relevance: float  # How relevant facets were
    usage_count: int
    last_updated: datetime


class FacetFilterMapper:
    """
    Maps queries to appropriate facets and filters.

    Provides intelligent facet and filter mapping for search optimization.
    """

    def __init__(self):
        """Initialize the facet filter mapper."""
        self._setup_mapping_patterns()
        logger.info("Initialized FacetFilterMapper")

    def _setup_mapping_patterns(self):
        """Setup mapping patterns for facets and filters."""
        self.facet_patterns = {
            "price_intent": {
                "facets": ["price_range", "discount", "sale"],
                "filters": ["min_price", "max_price", "on_sale"],
            },
            "color_intent": {
                "facets": ["color", "color_family"],
                "filters": ["color", "color_group"],
            },
            "size_intent": {
                "facets": ["size", "dimensions"],
                "filters": ["size", "width", "height", "length"],
            },
            "brand_intent": {
                "facets": ["brand", "manufacturer"],
                "filters": ["brand", "vendor"],
            },
            "material_intent": {
                "facets": ["material", "material_type"],
                "filters": ["material", "material_group"],
            },
            "style_intent": {
                "facets": ["style", "design", "theme"],
                "filters": ["style", "design_type", "theme"],
            },
        }

    def map_query_to_facets(
        self, query_analysis: Any, search_response: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Map a query to appropriate facets and filters.

        Args:
            query_analysis: QueryAnalysis object
            search_response: Search response data

        Returns:
            Dictionary with mapped facets and filters
        """
        mapped_facets = {}
        mapped_filters = {}

        # Get primary intent
        primary_intent = self._get_primary_intent(query_analysis)

        if primary_intent in self.facet_patterns:
            pattern = self.facet_patterns[primary_intent]

            # Map facets
            for facet in pattern["facets"]:
                if facet in search_response.get("available_facets", {}):
                    mapped_facets[facet] = self._get_facet_values(
                        search_response, facet
                    )

            # Map filters
            for filter_name in pattern["filters"]:
                if filter_name in search_response.get("available_filters", {}):
                    mapped_filters[filter_name] = self._get_filter_values(
                        search_response, filter_name
                    )

        # Calculate effectiveness
        filter_effectiveness = self._calculate_filter_effectiveness(search_response)
        facet_relevance = self._calculate_facet_relevance(
            mapped_facets, search_response
        )

        logger.debug(
            f"Mapped query to {len(mapped_facets)} facets and {len(mapped_filters)} filters"
        )

        return {
            "mapped_facets": mapped_facets,
            "mapped_filters": mapped_filters,
            "filter_effectiveness": filter_effectiveness,
            "facet_relevance": facet_relevance,
            "primary_intent": primary_intent,
        }

    def _get_primary_intent(self, query_analysis: Any) -> str:
        """
        Get the primary intent from query analysis.

        Args:
            query_analysis: QueryAnalysis object

        Returns:
            Primary intent type
        """
        if (
            hasattr(query_analysis, "detected_intents")
            and query_analysis.detected_intents
        ):
            # Return the first detected intent
            return list(query_analysis.detected_intents.keys())[0]
        return "general"

    def _get_facet_values(
        self, search_response: Dict[str, Any], facet_name: str
    ) -> List[str]:
        """
        Get facet values from search response.

        Args:
            search_response: Search response data
            facet_name: Name of the facet

        Returns:
            List of facet values
        """
        available_facets = search_response.get("available_facets", {})
        if facet_name in available_facets:
            return available_facets[facet_name].get("values", [])
        return []

    def _get_filter_values(
        self, search_response: Dict[str, Any], filter_name: str
    ) -> List[str]:
        """
        Get filter values from search response.

        Args:
            search_response: Search response data
            filter_name: Name of the filter

        Returns:
            List of filter values
        """
        available_filters = search_response.get("available_filters", {})
        if filter_name in available_filters:
            return available_filters[filter_name].get("values", [])
        return []

    def _calculate_filter_effectiveness(
        self,
        search_response: Dict[str, Any],
        threshold: float = DEFAULT_FILTER_EFFECTIVENESS_THRESHOLD,
    ) -> float:
        """
        Calculate how effective filters were in improving results.

        Args:
            search_response: Search response data
            threshold: Effectiveness threshold

        Returns:
            Filter effectiveness score between 0.0 and 1.0
        """
        # Check if filters were applied
        applied_filters = search_response.get("applied_filters", {})
        if not applied_filters:
            return 0.0

        # Calculate effectiveness based on result quality
        result_count = search_response.get("result_count", 0)
        total_count = search_response.get("total_count", 0)

        if total_count == 0:
            return 0.0

        # Effectiveness based on result relevance and count
        relevance_score = search_response.get("relevance_score", 0.5)
        result_ratio = min(result_count / total_count, 1.0)

        # Combine relevance and result ratio
        effectiveness = (relevance_score * 0.7) + (result_ratio * 0.3)

        return round(effectiveness, 2)

    def _calculate_facet_relevance(
        self,
        mapped_facets: Dict[str, Any],
        search_response: Dict[str, Any],
        threshold: float = DEFAULT_FACET_RELEVANCE_THRESHOLD,
    ) -> float:
        """
        Calculate how relevant the mapped facets were.

        Args:
            mapped_facets: Mapped facets
            search_response: Search response data
            threshold: Relevance threshold

        Returns:
            Facet relevance score between 0.0 and 1.0
        """
        if not mapped_facets:
            return 0.0

        # Calculate relevance based on facet usage
        total_facets = len(mapped_facets)
        used_facets = 0

        for facet_name, facet_values in mapped_facets.items():
            if facet_values and len(facet_values) > 0:
                used_facets += 1

        if total_facets == 0:
            return 0.0

        relevance = used_facets / total_facets

        # Boost relevance if facets were actually used in results
        if search_response.get("facets_used", False):
            relevance = min(relevance + 0.2, 1.0)

        return round(relevance, 2)

    def suggest_facets_for_query(
        self, query: str, available_facets: Dict[str, Any]
    ) -> List[str]:
        """
        Suggest facets for a given query.

        Args:
            query: Search query
            available_facets: Available facets

        Returns:
            List of suggested facet names
        """
        query_lower = query.lower()
        suggested_facets = []

        # Check for price-related terms
        price_terms = ["prijs", "price", "goedkoop", "duur", "korting", "sale"]
        if any(term in query_lower for term in price_terms):
            if "price_range" in available_facets:
                suggested_facets.append("price_range")
            if "discount" in available_facets:
                suggested_facets.append("discount")

        # Check for color-related terms
        color_terms = ["kleur", "color", "zwart", "rood", "blauw", "wit"]
        if any(term in query_lower for term in color_terms):
            if "color" in available_facets:
                suggested_facets.append("color")
            if "color_family" in available_facets:
                suggested_facets.append("color_family")

        # Check for size-related terms
        size_terms = ["maat", "size", "groot", "klein", "medium"]
        if any(term in query_lower for term in size_terms):
            if "size" in available_facets:
                suggested_facets.append("size")
            if "dimensions" in available_facets:
                suggested_facets.append("dimensions")

        # Check for brand-related terms
        brand_terms = ["merk", "brand", "fabrikant"]
        if any(term in query_lower for term in brand_terms):
            if "brand" in available_facets:
                suggested_facets.append("brand")
            if "manufacturer" in available_facets:
                suggested_facets.append("manufacturer")

        logger.debug(
            f"Suggested {len(suggested_facets)} facets for query: {suggested_facets}"
        )
        return suggested_facets

    def get_facet_statistics(self, search_response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get statistics about facets in search response.

        Args:
            search_response: Search response data

        Returns:
            Dictionary with facet statistics
        """
        available_facets = search_response.get("available_facets", {})
        applied_facets = search_response.get("applied_facets", {})

        total_facets = len(available_facets)
        applied_facet_count = len(applied_facets)

        facet_usage_rate = applied_facet_count / total_facets if total_facets > 0 else 0

        return {
            "total_facets": total_facets,
            "applied_facets": applied_facet_count,
            "facet_usage_rate": round(facet_usage_rate, 2),
            "available_facet_names": list(available_facets.keys()),
            "applied_facet_names": list(applied_facets.keys()),
        }

    def optimize_facet_selection(
        self, query_analysis: Any, available_facets: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Optimize facet selection based on query analysis.

        Args:
            query_analysis: QueryAnalysis object
            available_facets: Available facets

        Returns:
            Dictionary with optimized facet selection
        """
        optimized_facets = {}

        if hasattr(query_analysis, "detected_intents"):
            for intent_type, matches in query_analysis.detected_intents.items():
                if intent_type in self.facet_patterns:
                    pattern = self.facet_patterns[intent_type]

                    for facet in pattern["facets"]:
                        if facet in available_facets:
                            # Calculate facet priority based on intent confidence
                            confidence = query_analysis.intent_confidence.get(
                                intent_type, 0.5
                            )
                            optimized_facets[facet] = {
                                "priority": confidence,
                                "intent_type": intent_type,
                                "matches": matches,
                            }

        # Sort by priority
        sorted_facets = dict(
            sorted(
                optimized_facets.items(), key=lambda x: x[1]["priority"], reverse=True
            )
        )

        logger.debug(f"Optimized {len(sorted_facets)} facets for query")
        return sorted_facets
