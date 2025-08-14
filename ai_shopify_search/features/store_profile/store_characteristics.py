#!/usr/bin/env python3
"""
Store Characteristics Module

This module provides store characteristics calculation functionality.
Extracted from store_profile.py for better modularity.
"""

import logging
import statistics
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

# Constants
DEFAULT_CONFIDENCE_THRESHOLD = 0.7
DEFAULT_DATA_QUALITY_THRESHOLD = 0.7

# Price sensitivity thresholds
PRICE_SENSITIVITY_THRESHOLDS = {"low": 50.0, "medium": 200.0, "high": float("inf")}


@dataclass
class StoreCharacteristics:
    """Represents the characteristics of a store."""

    product_count: int
    price_range: Tuple[float, float]
    average_price: float
    median_price: float
    category_distribution: Dict[str, int]
    brand_distribution: Dict[str, int]
    material_distribution: Dict[str, int]
    color_distribution: Dict[str, int]
    size_distribution: Dict[str, int]
    seasonal_distribution: Dict[str, int]


class StoreCharacteristicsCalculator:
    """
    Calculator for store characteristics.

    Provides comprehensive analysis of store product mix and characteristics.
    """

    def __init__(self):
        """Initialize the store characteristics calculator."""
        logger.info("Initialized StoreCharacteristicsCalculator")

    def calculate_characteristics(
        self, store_data: List[Dict[str, Any]]
    ) -> StoreCharacteristics:
        """
        Calculate comprehensive store characteristics.

        Args:
            store_data: List of store product data

        Returns:
            StoreCharacteristics object with calculated characteristics
        """
        try:
            if not store_data:
                logger.warning("No store data provided, creating empty characteristics")
                return self._create_empty_characteristics()

            # Calculate price metrics
            prices = [
                item.get("price", 0.0)
                for item in store_data
                if item.get("price") is not None
            ]
            price_metrics = self._calculate_price_metrics(prices)

            # Calculate distributions
            distributions = self._calculate_distributions(store_data)

            # Calculate seasonal distribution
            seasonal_distribution = self._calculate_seasonal_distribution(store_data)

            characteristics = StoreCharacteristics(
                product_count=len(store_data),
                price_range=price_metrics.get("price_range", (0.0, 0.0)),
                average_price=price_metrics.get("average_price", 0.0),
                median_price=price_metrics.get("median_price", 0.0),
                category_distribution=distributions.get("category", {}),
                brand_distribution=distributions.get("brand", {}),
                material_distribution=distributions.get("material", {}),
                color_distribution=distributions.get("color", {}),
                size_distribution=distributions.get("size", {}),
                seasonal_distribution=seasonal_distribution,
            )

            logger.debug(f"Calculated characteristics for {len(store_data)} products")
            return characteristics

        except Exception as e:
            logger.error(f"Failed to calculate store characteristics: {e}")
            return self._create_empty_characteristics()

    def _calculate_price_metrics(self, prices: List[float]) -> Dict[str, float]:
        """
        Calculate price-related metrics.

        Args:
            prices: List of product prices

        Returns:
            Dictionary with price metrics
        """
        if not prices:
            return {
                "price_range": (0.0, 0.0),
                "average_price": 0.0,
                "median_price": 0.0,
                "min_price": 0.0,
                "max_price": 0.0,
                "price_std": 0.0,
            }

        try:
            min_price = min(prices)
            max_price = max(prices)
            average_price = statistics.mean(prices)
            median_price = statistics.median(prices)
            price_std = statistics.stdev(prices) if len(prices) > 1 else 0.0

            return {
                "price_range": (min_price, max_price),
                "average_price": average_price,
                "median_price": median_price,
                "min_price": min_price,
                "max_price": max_price,
                "price_std": price_std,
            }

        except Exception as e:
            logger.error(f"Failed to calculate price metrics: {e}")
            return {
                "price_range": (0.0, 0.0),
                "average_price": 0.0,
                "median_price": 0.0,
                "min_price": 0.0,
                "max_price": 0.0,
                "price_std": 0.0,
            }

    def _calculate_distributions(
        self, store_data: List[Dict[str, Any]]
    ) -> Dict[str, Dict[str, int]]:
        """
        Calculate various distributions from store data.

        Args:
            store_data: List of store product data

        Returns:
            Dictionary with various distributions
        """
        distributions = {
            "category": {},
            "brand": {},
            "material": {},
            "color": {},
            "size": {},
        }

        try:
            for item in store_data:
                # Category distribution
                category = item.get("product_type", "unknown")
                if category:
                    distributions["category"][category] = (
                        distributions["category"].get(category, 0) + 1
                    )

                # Brand distribution (from vendor)
                brand = item.get("vendor", "unknown")
                if brand:
                    distributions["brand"][brand] = (
                        distributions["brand"].get(brand, 0) + 1
                    )

                # Material, color, size distributions (from product_attributes)
                product_attributes = item.get("product_attributes", {})

                # Material distribution
                materials = product_attributes.get("materials", [])
                for material in materials:
                    if material:
                        distributions["material"][material] = (
                            distributions["material"].get(material, 0) + 1
                        )

                # Color distribution
                colors = product_attributes.get("colors", [])
                for color in colors:
                    if color:
                        distributions["color"][color] = (
                            distributions["color"].get(color, 0) + 1
                        )

                # Size distribution
                sizes = product_attributes.get("sizes", [])
                for size in sizes:
                    if size:
                        distributions["size"][size] = (
                            distributions["size"].get(size, 0) + 1
                        )

            logger.debug(
                f"Calculated distributions: {len(distributions['category'])} categories, "
                f"{len(distributions['brand'])} brands, {len(distributions['material'])} materials"
            )

            return distributions

        except Exception as e:
            logger.error(f"Failed to calculate distributions: {e}")
            return distributions

    def _calculate_seasonal_distribution(
        self, store_data: List[Dict[str, Any]]
    ) -> Dict[str, int]:
        """
        Calculate seasonal distribution from store data.

        Args:
            store_data: List of store product data

        Returns:
            Dictionary with seasonal distribution
        """
        seasonal_distribution = {
            "spring": 0,
            "summer": 0,
            "autumn": 0,
            "winter": 0,
            "all_season": 0,
        }

        try:
            for item in store_data:
                tags = item.get("tags", [])

                # Determine season based on tags
                season = self._determine_season_from_tags(tags)
                seasonal_distribution[season] = seasonal_distribution.get(season, 0) + 1

            logger.debug(f"Calculated seasonal distribution: {seasonal_distribution}")
            return seasonal_distribution

        except Exception as e:
            logger.error(f"Failed to calculate seasonal distribution: {e}")
            return seasonal_distribution

    def _determine_season_from_tags(self, tags: List[str]) -> str:
        """
        Determine season from product tags.

        Args:
            tags: List of product tags

        Returns:
            Season string (spring, summer, autumn, winter, all_season)
        """
        if not tags:
            return "all_season"

        tags_lower = [tag.lower() for tag in tags]

        # Spring tags
        spring_tags = ["spring", "lente", "bloemen", "groen", "fris"]
        if any(tag in tags_lower for tag in spring_tags):
            return "spring"

        # Summer tags
        summer_tags = ["summer", "zomer", "beach", "strand", "zonnig", "licht"]
        if any(tag in tags_lower for tag in summer_tags):
            return "summer"

        # Autumn tags
        autumn_tags = ["autumn", "herfst", "fall", "bruin", "oranje", "warm"]
        if any(tag in tags_lower for tag in autumn_tags):
            return "autumn"

        # Winter tags
        winter_tags = ["winter", "koud", "donker", "warm", "jas", "sjaal"]
        if any(tag in tags_lower for tag in winter_tags):
            return "winter"

        return "all_season"

    def _create_empty_characteristics(self) -> StoreCharacteristics:
        """
        Create empty store characteristics.

        Returns:
            Empty StoreCharacteristics object
        """
        return StoreCharacteristics(
            product_count=0,
            price_range=(0.0, 0.0),
            average_price=0.0,
            median_price=0.0,
            category_distribution={},
            brand_distribution={},
            material_distribution={},
            color_distribution={},
            size_distribution={},
            seasonal_distribution={
                "spring": 0,
                "summer": 0,
                "autumn": 0,
                "winter": 0,
                "all_season": 0,
            },
        )

    def calculate_confidence_score(self, store_data: List[Dict[str, Any]]) -> float:
        """
        Calculate confidence score for store characteristics.

        Args:
            store_data: List of store product data

        Returns:
            Confidence score between 0.0 and 1.0
        """
        try:
            if not store_data:
                return 0.0

            # Calculate data completeness
            total_fields = (
                len(store_data) * 10
            )  # Assuming 10 important fields per product
            filled_fields = 0

            for item in store_data:
                # Check important fields
                important_fields = ["title", "price", "product_type", "vendor", "tags"]
                for field in important_fields:
                    if item.get(field):
                        filled_fields += 1

                # Check product attributes
                product_attributes = item.get("product_attributes", {})
                if product_attributes:
                    filled_fields += 1

            completeness_score = (
                filled_fields / total_fields if total_fields > 0 else 0.0
            )

            # Calculate data quality based on price distribution
            prices = [
                item.get("price", 0.0)
                for item in store_data
                if item.get("price") is not None
            ]
            if prices:
                price_std = statistics.stdev(prices) if len(prices) > 1 else 0.0
                price_mean = statistics.mean(prices)
                price_quality = (
                    1.0 - min(price_std / price_mean, 1.0) if price_mean > 0 else 0.0
                )
            else:
                price_quality = 0.0

            # Combine scores
            confidence_score = (completeness_score * 0.7) + (price_quality * 0.3)

            logger.debug(f"Calculated confidence score: {confidence_score:.3f}")
            return min(max(confidence_score, 0.0), 1.0)

        except Exception as e:
            logger.error(f"Failed to calculate confidence score: {e}")
            return 0.0

    def calculate_data_quality_score(self, store_data: List[Dict[str, Any]]) -> float:
        """
        Calculate data quality score for store data.

        Args:
            store_data: List of store product data

        Returns:
            Data quality score between 0.0 and 1.0
        """
        try:
            if not store_data:
                return 0.0

            quality_scores = []

            for item in store_data:
                item_score = 0.0
                total_fields = 0

                # Check required fields
                required_fields = ["title", "price", "product_type"]
                for field in required_fields:
                    total_fields += 1
                    if item.get(field):
                        item_score += 1.0

                # Check optional fields
                optional_fields = [
                    "description",
                    "vendor",
                    "tags",
                    "product_attributes",
                ]
                for field in optional_fields:
                    total_fields += 1
                    if item.get(field):
                        item_score += 0.5

                # Calculate item quality
                if total_fields > 0:
                    quality_scores.append(item_score / total_fields)

            # Calculate overall quality
            if quality_scores:
                overall_quality = statistics.mean(quality_scores)
            else:
                overall_quality = 0.0

            logger.debug(f"Calculated data quality score: {overall_quality:.3f}")
            return min(max(overall_quality, 0.0), 1.0)

        except Exception as e:
            logger.error(f"Failed to calculate data quality score: {e}")
            return 0.0

    def get_characteristics_summary(
        self, characteristics: StoreCharacteristics
    ) -> Dict[str, Any]:
        """
        Get a summary of store characteristics.

        Args:
            characteristics: StoreCharacteristics object

        Returns:
            Dictionary with characteristics summary
        """
        return {
            "product_count": characteristics.product_count,
            "price_range": characteristics.price_range,
            "average_price": characteristics.average_price,
            "median_price": characteristics.median_price,
            "category_count": len(characteristics.category_distribution),
            "brand_count": len(characteristics.brand_distribution),
            "material_count": len(characteristics.material_distribution),
            "color_count": len(characteristics.color_distribution),
            "size_count": len(characteristics.size_distribution),
            "top_categories": sorted(
                characteristics.category_distribution.items(),
                key=lambda x: x[1],
                reverse=True,
            )[:5],
            "top_brands": sorted(
                characteristics.brand_distribution.items(),
                key=lambda x: x[1],
                reverse=True,
            )[:5],
        }
