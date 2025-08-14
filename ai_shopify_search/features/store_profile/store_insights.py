#!/usr/bin/env python3
"""
Store Insights Module

This module provides store insights generation functionality.
Extracted from store_profile.py for better modularity.
"""

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Constants
DEFAULT_PERFORMANCE_THRESHOLDS = {
    "search_score": 0.6,
    "fallback_usage": 0.3,
    "data_quality": 0.7,
}


@dataclass
class StoreInsight:
    """Represents a store insight."""

    type: str
    category: str
    message: str
    priority: str  # low, medium, high
    data: Optional[Dict[str, Any]] = None


class StoreInsightsGenerator:
    """
    Generator for store insights.

    Provides comprehensive analysis and insights for store optimization.
    """

    def __init__(self):
        """Initialize the store insights generator."""
        logger.info("Initialized StoreInsightsGenerator")

    def generate_insights(self, store_profile: Any) -> List[StoreInsight]:
        """
        Generate comprehensive insights for a store.

        Args:
            store_profile: Store profile object

        Returns:
            List of StoreInsight objects
        """
        try:
            insights = []

            # Generate price insights
            price_insights = self._generate_price_insights(store_profile)
            insights.extend(price_insights)

            # Generate category insights
            category_insights = self._generate_category_insights(store_profile)
            insights.extend(category_insights)

            # Generate performance insights
            performance_insights = self._generate_performance_insights(store_profile)
            insights.extend(performance_insights)

            # Generate search behavior insights
            search_insights = self._generate_search_behavior_insights(store_profile)
            insights.extend(search_insights)

            # Generate data quality insights
            data_quality_insights = self._generate_data_quality_insights(store_profile)
            insights.extend(data_quality_insights)

            logger.debug(
                f"Generated {len(insights)} insights for store {store_profile.store_id}"
            )
            return insights

        except Exception as e:
            logger.error(f"Failed to generate insights: {e}")
            return []

    def _generate_price_insights(self, store_profile: Any) -> List[StoreInsight]:
        """
        Generate price-related insights.

        Args:
            store_profile: Store profile object

        Returns:
            List of price insights
        """
        insights = []

        try:
            characteristics = store_profile.characteristics

            # Price range analysis
            min_price, max_price = characteristics.price_range
            avg_price = characteristics.average_price

            if max_price - min_price > 1000:
                insights.append(
                    StoreInsight(
                        type="price_range",
                        category="opportunity",
                        message=f"Wide price range (€{min_price:.2f} - €{max_price:.2f}) - consider segmenting by price tiers",
                        priority="medium",
                        data={
                            "min_price": min_price,
                            "max_price": max_price,
                            "range": max_price - min_price,
                        },
                    )
                )

            # Average price analysis
            if avg_price < 50:
                insights.append(
                    StoreInsight(
                        type="average_price",
                        category="opportunity",
                        message=f"Low average price (€{avg_price:.2f}) - consider premium products",
                        priority="medium",
                        data={"average_price": avg_price},
                    )
                )
            elif avg_price > 500:
                insights.append(
                    StoreInsight(
                        type="average_price",
                        category="opportunity",
                        message=f"High average price (€{avg_price:.2f}) - consider budget-friendly options",
                        priority="medium",
                        data={"average_price": avg_price},
                    )
                )

            # Price distribution analysis
            if characteristics.product_count > 0:
                price_distribution = characteristics.category_distribution
                if len(price_distribution) > 10:
                    insights.append(
                        StoreInsight(
                            type="price_distribution",
                            category="optimization",
                            message=f"Diverse price distribution across {len(price_distribution)} categories",
                            priority="low",
                            data={"category_count": len(price_distribution)},
                        )
                    )

            return insights

        except Exception as e:
            logger.error(f"Failed to generate price insights: {e}")
            return []

    def _generate_category_insights(self, store_profile: Any) -> List[StoreInsight]:
        """
        Generate category-related insights.

        Args:
            store_profile: Store profile object

        Returns:
            List of category insights
        """
        insights = []

        try:
            characteristics = store_profile.characteristics
            category_distribution = characteristics.category_distribution

            if not category_distribution:
                insights.append(
                    StoreInsight(
                        type="category_missing",
                        category="improvement_needed",
                        message="No category information available - consider adding product categories",
                        priority="high",
                    )
                )
                return insights

            # Category diversity analysis
            if len(category_distribution) < 3:
                insights.append(
                    StoreInsight(
                        type="category_diversity",
                        category="opportunity",
                        message=f"Limited category diversity ({len(category_distribution)} categories) - consider expanding product range",
                        priority="medium",
                        data={"category_count": len(category_distribution)},
                    )
                )

            # Top category analysis
            if category_distribution:
                top_category = max(category_distribution.items(), key=lambda x: x[1])
                top_category_name, top_category_count = top_category
                total_products = characteristics.product_count

                if total_products > 0:
                    top_category_percentage = (
                        top_category_count / total_products
                    ) * 100

                    if top_category_percentage > 50:
                        insights.append(
                            StoreInsight(
                                type="category_concentration",
                                category="opportunity",
                                message=f"High concentration in {top_category_name} ({top_category_percentage:.1f}%) - consider diversifying",
                                priority="medium",
                                data={
                                    "top_category": top_category_name,
                                    "percentage": top_category_percentage,
                                },
                            )
                        )

            # Category balance analysis
            if len(category_distribution) > 5:
                category_counts = list(category_distribution.values())
                avg_count = sum(category_counts) / len(category_counts)

                if any(count > avg_count * 3 for count in category_counts):
                    insights.append(
                        StoreInsight(
                            type="category_balance",
                            category="optimization",
                            message="Unbalanced category distribution - consider rebalancing inventory",
                            priority="low",
                            data={"category_count": len(category_distribution)},
                        )
                    )

            return insights

        except Exception as e:
            logger.error(f"Failed to generate category insights: {e}")
            return []

    def _generate_performance_insights(self, store_profile: Any) -> List[StoreInsight]:
        """
        Generate performance-related insights.

        Args:
            store_profile: Store profile object

        Returns:
            List of performance insights
        """
        insights = []

        try:
            performance_metrics = store_profile.performance_metrics

            # Search score analysis
            if (
                performance_metrics.avg_search_score
                < DEFAULT_PERFORMANCE_THRESHOLDS["search_score"]
            ):
                insights.append(
                    StoreInsight(
                        type="search_score",
                        category="improvement_needed",
                        message=f"Low average search score ({performance_metrics.avg_search_score:.3f}) - consider improving search relevance",
                        priority=(
                            "high"
                            if performance_metrics.avg_search_score < 0.4
                            else "medium"
                        ),
                        data={"avg_search_score": performance_metrics.avg_search_score},
                    )
                )

            # Response time analysis
            if performance_metrics.avg_response_time > 2.0:
                insights.append(
                    StoreInsight(
                        type="response_time",
                        category="improvement_needed",
                        message=f"High average response time ({performance_metrics.avg_response_time:.3f}s) - consider optimizing performance",
                        priority=(
                            "high"
                            if performance_metrics.avg_response_time > 5.0
                            else "medium"
                        ),
                        data={
                            "avg_response_time": performance_metrics.avg_response_time
                        },
                    )
                )

            # Cache hit rate analysis
            if performance_metrics.cache_hit_rate < 0.3:
                insights.append(
                    StoreInsight(
                        type="cache_hit_rate",
                        category="optimization",
                        message=f"Low cache hit rate ({performance_metrics.cache_hit_rate:.3f}) - consider improving caching strategy",
                        priority="medium",
                        data={"cache_hit_rate": performance_metrics.cache_hit_rate},
                    )
                )

            # Conversion rate analysis
            if performance_metrics.conversion_rate < 0.1:
                insights.append(
                    StoreInsight(
                        type="conversion_rate",
                        category="improvement_needed",
                        message=f"Low conversion rate ({performance_metrics.conversion_rate:.3f}) - consider improving search relevance and UX",
                        priority="high",
                        data={"conversion_rate": performance_metrics.conversion_rate},
                    )
                )

            # Fallback usage analysis
            if (
                performance_metrics.fallback_usage_rate
                > DEFAULT_PERFORMANCE_THRESHOLDS["fallback_usage"]
            ):
                insights.append(
                    StoreInsight(
                        type="fallback_usage",
                        category="improvement_needed",
                        message=f"High fallback usage rate ({performance_metrics.fallback_usage_rate:.3f}) - consider improving search accuracy",
                        priority="medium",
                        data={
                            "fallback_usage_rate": performance_metrics.fallback_usage_rate
                        },
                    )
                )

            return insights

        except Exception as e:
            logger.error(f"Failed to generate performance insights: {e}")
            return []

    def _generate_search_behavior_insights(
        self, store_profile: Any
    ) -> List[StoreInsight]:
        """
        Generate search behavior insights.

        Args:
            store_profile: Store profile object

        Returns:
            List of search behavior insights
        """
        insights = []

        try:
            search_characteristics = store_profile.search_characteristics

            # Price sensitivity analysis
            if search_characteristics.price_sensitivity == "high":
                insights.append(
                    StoreInsight(
                        type="price_sensitivity",
                        category="opportunity",
                        message="High price sensitivity detected - consider price optimization strategies",
                        priority="medium",
                        data={
                            "price_sensitivity": search_characteristics.price_sensitivity
                        },
                    )
                )

            # Category search analysis
            if len(search_characteristics.most_searched_categories) > 0:
                insights.append(
                    StoreInsight(
                        type="search_categories",
                        category="optimization",
                        message=f"Top searched categories: {', '.join(search_characteristics.most_searched_categories[:3])}",
                        priority="low",
                        data={
                            "top_categories": search_characteristics.most_searched_categories[
                                :5
                            ]
                        },
                    )
                )

            # Query patterns analysis
            if len(search_characteristics.common_query_patterns) > 0:
                insights.append(
                    StoreInsight(
                        type="query_patterns",
                        category="optimization",
                        message=f"Common query patterns detected - consider optimizing for these patterns",
                        priority="low",
                        data={
                            "common_patterns": search_characteristics.common_query_patterns[
                                :5
                            ]
                        },
                    )
                )

            # Seasonal trends analysis
            if len(search_characteristics.seasonal_trends) > 0:
                insights.append(
                    StoreInsight(
                        type="seasonal_trends",
                        category="opportunity",
                        message=f"Seasonal trends detected: {', '.join(search_characteristics.seasonal_trends)}",
                        priority="medium",
                        data={
                            "seasonal_trends": search_characteristics.seasonal_trends
                        },
                    )
                )

            # Brand popularity analysis
            if len(search_characteristics.popular_brands) > 0:
                insights.append(
                    StoreInsight(
                        type="brand_popularity",
                        category="optimization",
                        message=f"Popular brands: {', '.join(search_characteristics.popular_brands[:3])}",
                        priority="low",
                        data={
                            "popular_brands": search_characteristics.popular_brands[:5]
                        },
                    )
                )

            return insights

        except Exception as e:
            logger.error(f"Failed to generate search behavior insights: {e}")
            return []

    def _generate_data_quality_insights(self, store_profile: Any) -> List[StoreInsight]:
        """
        Generate data quality insights.

        Args:
            store_profile: Store profile object

        Returns:
            List of data quality insights
        """
        insights = []

        try:
            # Data quality score analysis
            if hasattr(store_profile, "data_quality_score"):
                data_quality_score = store_profile.data_quality_score

                if data_quality_score < DEFAULT_PERFORMANCE_THRESHOLDS["data_quality"]:
                    insights.append(
                        StoreInsight(
                            type="data_quality",
                            category="improvement_needed",
                            message=f"Low data quality score ({data_quality_score:.3f}) - consider improving product metadata",
                            priority="high",
                            data={"data_quality_score": data_quality_score},
                        )
                    )

            # Product count analysis
            characteristics = store_profile.characteristics
            if characteristics.product_count < 100:
                insights.append(
                    StoreInsight(
                        type="product_count",
                        category="opportunity",
                        message=f"Low product count ({characteristics.product_count}) - consider expanding inventory",
                        priority="medium",
                        data={"product_count": characteristics.product_count},
                    )
                )

            # Missing data analysis
            missing_fields = []
            if not characteristics.category_distribution:
                missing_fields.append("categories")
            if not characteristics.brand_distribution:
                missing_fields.append("brands")
            if not characteristics.material_distribution:
                missing_fields.append("materials")

            if missing_fields:
                insights.append(
                    StoreInsight(
                        type="missing_data",
                        category="improvement_needed",
                        message=f"Missing data for: {', '.join(missing_fields)} - consider adding this information",
                        priority="medium",
                        data={"missing_fields": missing_fields},
                    )
                )

            return insights

        except Exception as e:
            logger.error(f"Failed to generate data quality insights: {e}")
            return []

    def get_insights_summary(self, insights: List[StoreInsight]) -> Dict[str, Any]:
        """
        Get a summary of insights.

        Args:
            insights: List of StoreInsight objects

        Returns:
            Dictionary with insights summary
        """
        try:
            summary = {
                "total_insights": len(insights),
                "high_priority": len([i for i in insights if i.priority == "high"]),
                "medium_priority": len([i for i in insights if i.priority == "medium"]),
                "low_priority": len([i for i in insights if i.priority == "low"]),
                "categories": {
                    "improvement_needed": len(
                        [i for i in insights if i.category == "improvement_needed"]
                    ),
                    "opportunity": len(
                        [i for i in insights if i.category == "opportunity"]
                    ),
                    "optimization": len(
                        [i for i in insights if i.category == "optimization"]
                    ),
                },
                "types": {},
            }

            # Count insights by type
            for insight in insights:
                insight_type = insight.type
                summary["types"][insight_type] = (
                    summary["types"].get(insight_type, 0) + 1
                )

            return summary

        except Exception as e:
            logger.error(f"Failed to generate insights summary: {e}")
            return {"total_insights": 0}

    def filter_insights_by_priority(
        self, insights: List[StoreInsight], priority: str
    ) -> List[StoreInsight]:
        """
        Filter insights by priority.

        Args:
            insights: List of StoreInsight objects
            priority: Priority level (low, medium, high)

        Returns:
            Filtered list of insights
        """
        return [insight for insight in insights if insight.priority == priority]

    def filter_insights_by_category(
        self, insights: List[StoreInsight], category: str
    ) -> List[StoreInsight]:
        """
        Filter insights by category.

        Args:
            insights: List of StoreInsight objects
            category: Category (improvement_needed, opportunity, optimization)

        Returns:
            Filtered list of insights
        """
        return [insight for insight in insights if insight.category == category]
