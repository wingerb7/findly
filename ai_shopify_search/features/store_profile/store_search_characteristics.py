#!/usr/bin/env python3
"""
Store Search Characteristics Module

This module provides search characteristics analysis functionality for stores.
Extracted from store_profile.py for better modularity.
"""

import logging
import statistics
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Constants
DEFAULT_PRICE_SENSITIVITY_THRESHOLDS = {
    "low": 50.0,
    "medium": 200.0,
    "high": float("inf"),
}


@dataclass
class SearchCharacteristics:
    """Represents search characteristics of a store."""

    most_searched_categories: List[str]
    common_query_patterns: List[str]
    price_sensitivity: str  # low, medium, high
    seasonal_trends: List[str]
    popular_brands: List[str]
    popular_materials: List[str]
    popular_colors: List[str]


class StoreSearchCharacteristicsAnalyzer:
    """
    Analyzer for store search characteristics.

    Provides comprehensive analysis of search behavior and patterns.
    """

    def __init__(self):
        """Initialize the store search characteristics analyzer."""
        logger.info("Initialized StoreSearchCharacteristicsAnalyzer")

    def analyze_search_characteristics(
        self, store_id: str, search_data: List[Dict[str, Any]]
    ) -> SearchCharacteristics:
        """
        Analyze search characteristics for a store.

        Args:
            store_id: Store identifier
            search_data: List of search data points

        Returns:
            SearchCharacteristics object with analyzed characteristics
        """
        try:
            if not search_data:
                logger.warning(
                    f"No search data provided for store {store_id}, creating empty characteristics"
                )
                return self._create_empty_search_characteristics()

            # Analyze most searched categories
            most_searched_categories = self._analyze_most_searched_categories(
                search_data
            )

            # Analyze common query patterns
            common_query_patterns = self._analyze_common_query_patterns(search_data)

            # Determine price sensitivity
            price_sensitivity = self._determine_price_sensitivity(store_id, search_data)

            # Analyze seasonal trends
            seasonal_trends = self._analyze_seasonal_trends(search_data)

            # Analyze popular brands
            popular_brands = self._analyze_popular_brands(search_data)

            # Analyze popular materials
            popular_materials = self._analyze_popular_materials(search_data)

            # Analyze popular colors
            popular_colors = self._analyze_popular_colors(search_data)

            characteristics = SearchCharacteristics(
                most_searched_categories=most_searched_categories,
                common_query_patterns=common_query_patterns,
                price_sensitivity=price_sensitivity,
                seasonal_trends=seasonal_trends,
                popular_brands=popular_brands,
                popular_materials=popular_materials,
                popular_colors=popular_colors,
            )

            logger.debug(
                f"Analyzed search characteristics for store {store_id}: "
                f"{len(most_searched_categories)} categories, "
                f"{len(common_query_patterns)} patterns, "
                f"price_sensitivity={price_sensitivity}"
            )

            return characteristics

        except Exception as e:
            logger.error(
                f"Failed to analyze search characteristics for store {store_id}: {e}"
            )
            return self._create_empty_search_characteristics()

    def _analyze_most_searched_categories(
        self, search_data: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Analyze most searched categories.

        Args:
            search_data: List of search data points

        Returns:
            List of most searched categories
        """
        try:
            category_counts = Counter()

            for item in search_data:
                # Extract categories from search results
                results = item.get("results", [])
                for result in results:
                    category = result.get("product_type") or result.get("category")
                    if category:
                        category_counts[category] += 1

                # Also check query patterns for category mentions
                query = item.get("query", "").lower()
                if "shirt" in query or "tshirt" in query:
                    category_counts["shirts"] += 1
                elif "pants" in query or "trousers" in query:
                    category_counts["pants"] += 1
                elif "shoes" in query or "sneakers" in query:
                    category_counts["shoes"] += 1
                elif "dress" in query:
                    category_counts["dresses"] += 1

            # Return top 5 categories
            return [category for category, count in category_counts.most_common(5)]

        except Exception as e:
            logger.error(f"Failed to analyze most searched categories: {e}")
            return []

    def _analyze_common_query_patterns(
        self, search_data: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Analyze common query patterns.

        Args:
            search_data: List of search data points

        Returns:
            List of common query patterns
        """
        try:
            query_patterns = Counter()

            for item in search_data:
                query = item.get("query", "").lower()
                if not query:
                    continue

                # Extract common patterns
                words = query.split()
                if len(words) >= 2:
                    # Bigrams
                    for i in range(len(words) - 1):
                        bigram = f"{words[i]} {words[i+1]}"
                        query_patterns[bigram] += 1

                # Common prefixes
                if query.startswith("blue "):
                    query_patterns["blue_*"] += 1
                elif query.startswith("red "):
                    query_patterns["red_*"] += 1
                elif query.startswith("black "):
                    query_patterns["black_*"] += 1
                elif query.startswith("white "):
                    query_patterns["white_*"] += 1

            # Return top 10 patterns
            return [pattern for pattern, count in query_patterns.most_common(10)]

        except Exception as e:
            logger.error(f"Failed to analyze common query patterns: {e}")
            return []

    def _determine_price_sensitivity(
        self, store_id: str, search_data: List[Dict[str, Any]]
    ) -> str:
        """
        Determine price sensitivity for a store.

        Args:
            store_id: Store identifier
            search_data: List of search data points

        Returns:
            Price sensitivity string (low, medium, high)
        """
        try:
            if not search_data:
                return "medium"

            # Analyze price-related search behavior
            price_related_searches = 0
            total_searches = len(search_data)

            for item in search_data:
                query = item.get("query", "").lower()

                # Check for price-related terms
                price_terms = [
                    "cheap",
                    "expensive",
                    "budget",
                    "price",
                    "cost",
                    "affordable",
                    "luxury",
                ]
                if any(term in query for term in price_terms):
                    price_related_searches += 1

                # Check for price filters applied
                if item.get("price_filter_applied", False):
                    price_related_searches += 1

            # Calculate price sensitivity ratio
            price_sensitivity_ratio = (
                price_related_searches / total_searches if total_searches > 0 else 0.0
            )

            # Determine sensitivity level
            if price_sensitivity_ratio > 0.3:
                return "high"
            elif price_sensitivity_ratio > 0.1:
                return "medium"
            else:
                return "low"

        except Exception as e:
            logger.error(f"Failed to determine price sensitivity: {e}")
            return "medium"

    def _analyze_seasonal_trends(self, search_data: List[Dict[str, Any]]) -> List[str]:
        """
        Analyze seasonal trends in search data.

        Args:
            search_data: List of search data points

        Returns:
            List of seasonal trends
        """
        try:
            seasonal_counts = Counter()

            for item in search_data:
                query = item.get("query", "").lower()
                timestamp = item.get("timestamp")

                if not query or not timestamp:
                    continue

                # Determine season from timestamp
                if isinstance(timestamp, str):
                    try:
                        timestamp = datetime.fromisoformat(
                            timestamp.replace("Z", "+00:00")
                        )
                    except:
                        continue

                month = timestamp.month

                # Map months to seasons
                if month in [3, 4, 5]:
                    season = "spring"
                elif month in [6, 7, 8]:
                    season = "summer"
                elif month in [9, 10, 11]:
                    season = "autumn"
                else:
                    season = "winter"

                seasonal_counts[season] += 1

                # Also check for seasonal terms in queries
                seasonal_terms = {
                    "spring": ["spring", "lente", "bloemen", "groen"],
                    "summer": ["summer", "zomer", "beach", "strand"],
                    "autumn": ["autumn", "herfst", "fall", "bruin"],
                    "winter": ["winter", "koud", "warm", "jas"],
                }

                for season_name, terms in seasonal_terms.items():
                    if any(term in query for term in terms):
                        seasonal_counts[season_name] += 1

            # Return seasons with significant activity
            return [
                season for season, count in seasonal_counts.most_common() if count > 0
            ]

        except Exception as e:
            logger.error(f"Failed to analyze seasonal trends: {e}")
            return []

    def _analyze_popular_brands(self, search_data: List[Dict[str, Any]]) -> List[str]:
        """
        Analyze popular brands in search data.

        Args:
            search_data: List of search data points

        Returns:
            List of popular brands
        """
        try:
            brand_counts = Counter()

            for item in search_data:
                # Extract brands from search results
                results = item.get("results", [])
                for result in results:
                    brand = result.get("vendor") or result.get("brand")
                    if brand:
                        brand_counts[brand] += 1

                # Also check query for brand mentions
                query = item.get("query", "").lower()
                common_brands = ["nike", "adidas", "puma", "reebok", "converse", "vans"]
                for brand in common_brands:
                    if brand in query:
                        brand_counts[brand] += 1

            # Return top 10 brands
            return [brand for brand, count in brand_counts.most_common(10)]

        except Exception as e:
            logger.error(f"Failed to analyze popular brands: {e}")
            return []

    def _analyze_popular_materials(
        self, search_data: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Analyze popular materials in search data.

        Args:
            search_data: List of search data points

        Returns:
            List of popular materials
        """
        try:
            material_counts = Counter()

            for item in search_data:
                # Extract materials from search results
                results = item.get("results", [])
                for result in results:
                    product_attributes = result.get("product_attributes", {})
                    materials = product_attributes.get("materials", [])
                    for material in materials:
                        if material:
                            material_counts[material] += 1

                # Also check query for material mentions
                query = item.get("query", "").lower()
                common_materials = [
                    "cotton",
                    "wool",
                    "silk",
                    "leather",
                    "denim",
                    "polyester",
                ]
                for material in common_materials:
                    if material in query:
                        material_counts[material] += 1

            # Return top 10 materials
            return [material for material, count in material_counts.most_common(10)]

        except Exception as e:
            logger.error(f"Failed to analyze popular materials: {e}")
            return []

    def _analyze_popular_colors(self, search_data: List[Dict[str, Any]]) -> List[str]:
        """
        Analyze popular colors in search data.

        Args:
            search_data: List of search data points

        Returns:
            List of popular colors
        """
        try:
            color_counts = Counter()

            for item in search_data:
                # Extract colors from search results
                results = item.get("results", [])
                for result in results:
                    product_attributes = result.get("product_attributes", {})
                    colors = product_attributes.get("colors", [])
                    for color in colors:
                        if color:
                            color_counts[color] += 1

                # Also check query for color mentions
                query = item.get("query", "").lower()
                common_colors = [
                    "blue",
                    "red",
                    "green",
                    "yellow",
                    "black",
                    "white",
                    "brown",
                    "pink",
                    "purple",
                    "orange",
                ]
                for color in common_colors:
                    if color in query:
                        color_counts[color] += 1

            # Return top 10 colors
            return [color for color, count in color_counts.most_common(10)]

        except Exception as e:
            logger.error(f"Failed to analyze popular colors: {e}")
            return []

    def _create_empty_search_characteristics(self) -> SearchCharacteristics:
        """
        Create empty search characteristics.

        Returns:
            Empty SearchCharacteristics object
        """
        return SearchCharacteristics(
            most_searched_categories=[],
            common_query_patterns=[],
            price_sensitivity="medium",
            seasonal_trends=[],
            popular_brands=[],
            popular_materials=[],
            popular_colors=[],
        )

    def get_search_characteristics_summary(
        self, characteristics: SearchCharacteristics
    ) -> Dict[str, Any]:
        """
        Get a summary of search characteristics.

        Args:
            characteristics: SearchCharacteristics object

        Returns:
            Dictionary with search characteristics summary
        """
        return {
            "most_searched_categories": characteristics.most_searched_categories[:5],
            "common_query_patterns": characteristics.common_query_patterns[:5],
            "price_sensitivity": characteristics.price_sensitivity,
            "seasonal_trends": characteristics.seasonal_trends,
            "popular_brands": characteristics.popular_brands[:5],
            "popular_materials": characteristics.popular_materials[:5],
            "popular_colors": characteristics.popular_colors[:5],
            "total_categories": len(characteristics.most_searched_categories),
            "total_patterns": len(characteristics.common_query_patterns),
            "total_brands": len(characteristics.popular_brands),
            "total_materials": len(characteristics.popular_materials),
            "total_colors": len(characteristics.popular_colors),
        }
