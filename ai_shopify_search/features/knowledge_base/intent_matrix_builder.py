#!/usr/bin/env python3
"""
Intent Matrix Builder Module

This module provides intent success matrix building functionality.
It handles the creation and analysis of intent success matrices from benchmark results.
"""

import logging
import statistics
from datetime import datetime
from typing import Any, Dict, List, Optional

import pandas as pd

logger = logging.getLogger(__name__)


class IntentMatrixBuilder:
    """
    Builder for intent success matrices from benchmark results.

    Provides methods for building and analyzing intent success matrices
    to understand user intent patterns and success rates.
    """

    def __init__(self):
        """Initialize the intent matrix builder."""
        logger.info("Initialized IntentMatrixBuilder")

    def build_intent_success_matrix(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Build intent success matrix from benchmark results.

        Args:
            df: Benchmark results dataframe

        Returns:
            List of intent success matrix entries
        """
        try:
            matrix_entries = []

            # Extract intent distributions
            price_intent_dist = self._extract_intent_distribution(df, "price_intent")
            category_intent_dist = self._extract_intent_distribution(
                df, "category_intent"
            )
            brand_intent_dist = self._extract_intent_distribution(df, "brand_intent")
            color_intent_dist = self._extract_intent_distribution(df, "color_intent")
            material_intent_dist = self._extract_intent_distribution(
                df, "material_intent"
            )

            # Build matrix entries for each intent type
            matrix_entries.extend(
                self._build_intent_entries("price_intent", price_intent_dist, df)
            )
            matrix_entries.extend(
                self._build_intent_entries("category_intent", category_intent_dist, df)
            )
            matrix_entries.extend(
                self._build_intent_entries("brand_intent", brand_intent_dist, df)
            )
            matrix_entries.extend(
                self._build_intent_entries("color_intent", color_intent_dist, df)
            )
            matrix_entries.extend(
                self._build_intent_entries("material_intent", material_intent_dist, df)
            )

            logger.info(
                f"Built intent success matrix with {len(matrix_entries)} entries"
            )
            return matrix_entries

        except Exception as e:
            logger.error(f"Error building intent success matrix: {e}")
            return []

    def _extract_intent_distribution(
        self, df: pd.DataFrame, intent_type: str
    ) -> Dict[str, int]:
        """
        Extract intent distribution for a specific intent type.

        Args:
            df: Benchmark results dataframe
            intent_type: Type of intent to extract

        Returns:
            Dictionary of intent distribution
        """
        try:
            if intent_type not in df.columns:
                return {}

            # Count occurrences of each intent value
            intent_counts = df[intent_type].value_counts().to_dict()
            return intent_counts

        except Exception as e:
            logger.error(f"Error extracting {intent_type} distribution: {e}")
            return {}

    def _build_intent_entries(
        self, intent_type: str, intent_dist: Dict[str, int], df: pd.DataFrame
    ) -> List[Dict[str, Any]]:
        """
        Build intent entries for a specific intent type.

        Args:
            intent_type: Type of intent
            intent_dist: Intent distribution
            df: Benchmark results dataframe

        Returns:
            List of intent matrix entries
        """
        try:
            entries = []

            for intent_value, count in intent_dist.items():
                # Filter dataframe for this intent value
                intent_df = df[df[intent_type] == intent_value]

                if len(intent_df) == 0:
                    continue

                # Calculate success metrics
                success_rate = (
                    intent_df["success_rate"].mean()
                    if "success_rate" in intent_df.columns
                    else 0.0
                )
                avg_relevance_score = (
                    intent_df["relevance_score"].mean()
                    if "relevance_score" in intent_df.columns
                    else 0.0
                )
                avg_response_time = (
                    intent_df["response_time"].mean()
                    if "response_time" in intent_df.columns
                    else 0.0
                )

                # Calculate usage metrics
                price_filter_usage_rate = (
                    intent_df["price_filter_used"].mean()
                    if "price_filter_used" in intent_df.columns
                    else 0.0
                )
                fallback_usage_rate = (
                    intent_df["fallback_used"].mean()
                    if "fallback_used" in intent_df.columns
                    else 0.0
                )

                # Calculate confidence score
                confidence_score = self._calculate_intent_confidence(
                    success_rate, avg_relevance_score, count, len(df)
                )

                entry = {
                    "intent_type": intent_type,
                    "intent_value": intent_value,
                    "occurrence_count": count,
                    "success_rate": success_rate,
                    "avg_relevance_score": avg_relevance_score,
                    "avg_response_time": avg_response_time,
                    "price_filter_usage_rate": price_filter_usage_rate,
                    "fallback_usage_rate": fallback_usage_rate,
                    "confidence_score": confidence_score,
                    "created_at": datetime.now().isoformat(),
                }

                entries.append(entry)

            return entries

        except Exception as e:
            logger.error(f"Error building intent entries for {intent_type}: {e}")
            return []

    def _calculate_intent_confidence(
        self, success_rate: float, relevance_score: float, count: int, total_count: int
    ) -> float:
        """
        Calculate confidence score for an intent.

        Args:
            success_rate: Success rate for this intent
            relevance_score: Average relevance score
            count: Number of occurrences
            total_count: Total number of records

        Returns:
            Confidence score between 0.0 and 1.0
        """
        try:
            # Base confidence on success rate and relevance score
            base_confidence = (success_rate + relevance_score) / 2

            # Adjust for sample size (more data = higher confidence)
            sample_size_factor = min(count / 10.0, 1.0)

            # Adjust for relative frequency
            frequency_factor = min(count / total_count * 10, 1.0)

            # Combine factors
            confidence = (
                base_confidence * 0.6
                + sample_size_factor * 0.2
                + frequency_factor * 0.2
            )
            return min(1.0, confidence)

        except Exception as e:
            logger.error(f"Error calculating intent confidence: {e}")
            return 0.5

    def analyze_intent_performance(
        self, matrix_entries: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Analyze performance of intents based on matrix entries.

        Args:
            matrix_entries: List of intent matrix entries

        Returns:
            Intent performance analysis
        """
        try:
            if not matrix_entries:
                return {
                    "total_intents": 0,
                    "avg_success_rate": 0.0,
                    "avg_relevance_score": 0.0,
                    "intent_types": {},
                    "top_performing_intents": [],
                    "problematic_intents": [],
                }

            # Group by intent type
            intent_types = {}
            for entry in matrix_entries:
                intent_type = entry["intent_type"]
                if intent_type not in intent_types:
                    intent_types[intent_type] = []
                intent_types[intent_type].append(entry)

            # Calculate overall metrics
            total_intents = len(matrix_entries)
            avg_success_rate = statistics.mean(
                [e["success_rate"] for e in matrix_entries]
            )
            avg_relevance_score = statistics.mean(
                [e["avg_relevance_score"] for e in matrix_entries]
            )

            # Analyze each intent type
            intent_type_analysis = {}
            for intent_type, entries in intent_types.items():
                intent_type_analysis[intent_type] = {
                    "count": len(entries),
                    "avg_success_rate": statistics.mean(
                        [e["success_rate"] for e in entries]
                    ),
                    "avg_relevance_score": statistics.mean(
                        [e["avg_relevance_score"] for e in entries]
                    ),
                    "avg_confidence": statistics.mean(
                        [e["confidence_score"] for e in entries]
                    ),
                }

            # Identify top performing intents
            top_performing_intents = sorted(
                matrix_entries, key=lambda x: x["success_rate"], reverse=True
            )[:5]

            # Identify problematic intents
            problematic_intents = [
                e
                for e in matrix_entries
                if e["success_rate"] < 0.5 or e["avg_relevance_score"] < 0.5
            ][:5]

            return {
                "total_intents": total_intents,
                "avg_success_rate": avg_success_rate,
                "avg_relevance_score": avg_relevance_score,
                "intent_types": intent_type_analysis,
                "top_performing_intents": [
                    {
                        "intent_type": e["intent_type"],
                        "intent_value": e["intent_value"],
                        "success_rate": e["success_rate"],
                        "avg_relevance_score": e["avg_relevance_score"],
                        "confidence_score": e["confidence_score"],
                    }
                    for e in top_performing_intents
                ],
                "problematic_intents": [
                    {
                        "intent_type": e["intent_type"],
                        "intent_value": e["intent_value"],
                        "success_rate": e["success_rate"],
                        "avg_relevance_score": e["avg_relevance_score"],
                        "confidence_score": e["confidence_score"],
                    }
                    for e in problematic_intents
                ],
            }

        except Exception as e:
            logger.error(f"Error analyzing intent performance: {e}")
            return {
                "total_intents": 0,
                "avg_success_rate": 0.0,
                "avg_relevance_score": 0.0,
                "intent_types": {},
                "top_performing_intents": [],
                "problematic_intents": [],
            }

    def get_intent_recommendations(
        self, matrix_entries: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Get recommendations based on intent analysis.

        Args:
            matrix_entries: List of intent matrix entries

        Returns:
            List of recommendations
        """
        try:
            recommendations = []

            if not matrix_entries:
                return ["Monitor intent patterns regularly"]

            # Analyze success rates
            success_rates = [e["success_rate"] for e in matrix_entries]
            avg_success_rate = statistics.mean(success_rates)

            if avg_success_rate < 0.7:
                recommendations.append("Improve intent recognition success rates")

            # Analyze relevance scores
            relevance_scores = [e["avg_relevance_score"] for e in matrix_entries]
            avg_relevance_score = statistics.mean(relevance_scores)

            if avg_relevance_score < 0.6:
                recommendations.append("Enhance intent-based relevance scoring")

            # Analyze intent types
            intent_types = {}
            for entry in matrix_entries:
                intent_type = entry["intent_type"]
                if intent_type not in intent_types:
                    intent_types[intent_type] = []
                intent_types[intent_type].append(entry["success_rate"])

            # Check for underperforming intent types
            for intent_type, success_rates in intent_types.items():
                avg_type_success = statistics.mean(success_rates)
                if avg_type_success < 0.6:
                    recommendations.append(
                        f"Improve {intent_type} recognition accuracy"
                    )

            # Analyze confidence scores
            confidence_scores = [e["confidence_score"] for e in matrix_entries]
            avg_confidence = statistics.mean(confidence_scores)

            if avg_confidence < 0.5:
                recommendations.append("Increase confidence in intent recognition")

            # Add general recommendations
            if len(recommendations) == 0:
                recommendations.append("Monitor intent performance regularly")
                recommendations.append("Implement A/B testing for intent recognition")

            return recommendations

        except Exception as e:
            logger.error(f"Error getting intent recommendations: {e}")
            return ["Monitor intent patterns regularly"]
