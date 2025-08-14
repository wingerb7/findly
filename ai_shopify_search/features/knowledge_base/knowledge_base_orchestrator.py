#!/usr/bin/env python3
"""
Knowledge Base Orchestrator Module

This module provides unified orchestration for knowledge base functionality.
It coordinates store profile management, pattern analysis, intent matrix building,
benchmark history management, and transfer learning.
"""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

import pandas as pd

from .benchmark_history_manager import BenchmarkHistoryManager
from .intent_matrix_builder import IntentMatrixBuilder
from .pattern_analyzer import PatternAnalyzer, QueryPattern, TransferablePattern
from .store_profile_manager import StoreProfile, StoreProfileManager, StoreSimilarity

logger = logging.getLogger(__name__)


class KnowledgeBaseOrchestrator:
    """
    Main orchestrator for knowledge base functionality.

    Provides a unified interface for all knowledge base operations
    including store profile management, pattern analysis, and transfer learning.
    """

    def __init__(self, db_path: str = None):
        """
        Initialize the knowledge base orchestrator.

        Args:
            db_path: Database path (optional)
        """
        self.store_profile_manager = StoreProfileManager(db_path)
        self.pattern_analyzer = PatternAnalyzer()
        self.intent_matrix_builder = IntentMatrixBuilder()
        self.benchmark_history_manager = BenchmarkHistoryManager(db_path)

        logger.info("Initialized KnowledgeBaseOrchestrator")

    # Store Profile Management

    def build_store_profile(self, df: pd.DataFrame, store_id: str) -> StoreProfile:
        """
        Build a comprehensive store profile from benchmark results.

        Args:
            df: Benchmark results dataframe
            store_id: Store ID

        Returns:
            StoreProfile object
        """
        try:
            logger.info(f"Building store profile for {store_id}")

            # Build store profile
            profile = self.store_profile_manager.build_store_profile(df, store_id)

            # Save store profile
            self.store_profile_manager.save_store_profile(profile)

            # Save benchmark history
            self.benchmark_history_manager.save_benchmark_history(df, store_id)

            logger.info(f"Successfully built and saved store profile for {store_id}")
            return profile

        except Exception as e:
            logger.error(f"Error building store profile for {store_id}: {e}")
            return self.store_profile_manager._create_default_profile(store_id)

    def get_store_profile(self, store_id: str) -> Optional[StoreProfile]:
        """
        Get store profile from database.

        Args:
            store_id: Store ID

        Returns:
            StoreProfile object or None
        """
        return self.store_profile_manager.get_store_profile(store_id)

    def find_similar_stores(
        self, store_id: str, limit: int = 5
    ) -> List[StoreSimilarity]:
        """
        Find similar stores for transfer learning.

        Args:
            store_id: Store ID
            limit: Maximum number of similar stores to return

        Returns:
            List of StoreSimilarity objects
        """
        return self.store_profile_manager.find_similar_stores(store_id, limit)

    # Pattern Analysis

    def extract_query_patterns(self, df: pd.DataFrame) -> List[QueryPattern]:
        """
        Extract query patterns from benchmark results.

        Args:
            df: Benchmark results dataframe

        Returns:
            List of QueryPattern objects
        """
        return self.pattern_analyzer.extract_query_patterns(df)

    def analyze_pattern_performance(
        self, patterns: List[QueryPattern]
    ) -> Dict[str, Any]:
        """
        Analyze performance of query patterns.

        Args:
            patterns: List of QueryPattern objects

        Returns:
            Performance analysis results
        """
        return self.pattern_analyzer.analyze_pattern_performance(patterns)

    def extract_transferable_patterns(
        self, store_profiles: List[StoreProfile], source_store_id: str
    ) -> List[TransferablePattern]:
        """
        Extract transferable patterns from store profiles.

        Args:
            store_profiles: List of store profiles
            source_store_id: Source store ID

        Returns:
            List of TransferablePattern objects
        """
        return self.pattern_analyzer.extract_transferable_patterns(
            store_profiles, source_store_id
        )

    def analyze_transfer_potential(
        self, transferable_patterns: List[TransferablePattern]
    ) -> Dict[str, Any]:
        """
        Analyze transfer potential of patterns.

        Args:
            transferable_patterns: List of TransferablePattern objects

        Returns:
            Transfer potential analysis
        """
        return self.pattern_analyzer.analyze_transfer_potential(transferable_patterns)

    # Intent Matrix Building

    def build_intent_success_matrix(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Build intent success matrix from benchmark results.

        Args:
            df: Benchmark results dataframe

        Returns:
            List of intent success matrix entries
        """
        return self.intent_matrix_builder.build_intent_success_matrix(df)

    def analyze_intent_performance(
        self, matrix_entries: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Analyze performance of intents.

        Args:
            matrix_entries: List of intent matrix entries

        Returns:
            Intent performance analysis
        """
        return self.intent_matrix_builder.analyze_intent_performance(matrix_entries)

    # Benchmark History Management

    def get_benchmark_history(
        self, store_id: str, limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get benchmark history for a store.

        Args:
            store_id: Store ID
            limit: Maximum number of history entries to return

        Returns:
            List of benchmark history entries
        """
        return self.benchmark_history_manager.get_benchmark_history(store_id, limit)

    def get_benchmark_summary(self, store_id: str) -> Dict[str, Any]:
        """
        Get benchmark summary for a store.

        Args:
            store_id: Store ID

        Returns:
            Benchmark summary
        """
        return self.benchmark_history_manager.get_benchmark_summary(store_id)

    # Transfer Learning

    def generate_transfer_recommendations(self, target_store_id: str) -> Dict[str, Any]:
        """
        Generate transfer learning recommendations for a target store.

        Args:
            target_store_id: Target store ID

        Returns:
            Transfer recommendations
        """
        try:
            logger.info(f"Generating transfer recommendations for {target_store_id}")

            # Get target store profile
            target_profile = self.get_store_profile(target_store_id)
            if not target_profile:
                logger.warning(f"Target store {target_store_id} not found")
                return {
                    "target_store_id": target_store_id,
                    "similar_stores": [],
                    "transferable_patterns": [],
                    "recommendations": ["Store profile not found"],
                    "confidence_score": 0.0,
                }

            # Find similar stores
            similar_stores = self.find_similar_stores(target_store_id, limit=5)
            if not similar_stores:
                logger.warning(f"No similar stores found for {target_store_id}")
                return {
                    "target_store_id": target_store_id,
                    "similar_stores": [],
                    "transferable_patterns": [],
                    "recommendations": ["No similar stores found"],
                    "confidence_score": 0.0,
                }

            # Get store profiles for similar stores
            similar_profiles = []
            for similarity in similar_stores:
                profile = self.get_store_profile(similarity.store2_id)
                if profile:
                    similar_profiles.append(profile)

            # Extract transferable patterns
            transferable_patterns = self.extract_transferable_patterns(
                similar_profiles, target_store_id
            )

            # Analyze transfer potential
            transfer_analysis = self.analyze_transfer_potential(transferable_patterns)

            # Generate recommendations
            recommendations = self._generate_transfer_recommendations(
                target_profile, similar_stores, transferable_patterns
            )

            # Calculate overall confidence
            confidence_score = self._calculate_transfer_confidence(
                similar_stores, transferable_patterns
            )

            return {
                "target_store_id": target_store_id,
                "similar_stores": [
                    {
                        "store_id": s.store2_id,
                        "similarity_score": s.similarity_score,
                        "confidence_score": s.confidence_score,
                    }
                    for s in similar_stores
                ],
                "transferable_patterns": [
                    {
                        "pattern_text": p.pattern_text,
                        "pattern_type": p.pattern_type,
                        "transfer_potential": p.transfer_potential,
                        "confidence_score": p.confidence_score,
                    }
                    for p in transferable_patterns[:10]  # Top 10 patterns
                ],
                "recommendations": recommendations,
                "confidence_score": confidence_score,
                "transfer_analysis": transfer_analysis,
            }

        except Exception as e:
            logger.error(
                f"Error generating transfer recommendations for {target_store_id}: {e}"
            )
            return {
                "target_store_id": target_store_id,
                "similar_stores": [],
                "transferable_patterns": [],
                "recommendations": ["Error generating transfer recommendations"],
                "confidence_score": 0.0,
            }

    def _generate_transfer_recommendations(
        self,
        target_profile: StoreProfile,
        similar_stores: List[StoreSimilarity],
        transferable_patterns: List[TransferablePattern],
    ) -> List[str]:
        """
        Generate transfer recommendations based on similar stores and patterns.

        Args:
            target_profile: Target store profile
            similar_stores: List of similar stores
            transferable_patterns: List of transferable patterns

        Returns:
            List of recommendations
        """
        try:
            recommendations = []

            # Analyze similarity scores
            avg_similarity = sum(s.similarity_score for s in similar_stores) / len(
                similar_stores
            )
            if avg_similarity < 0.5:
                recommendations.append(
                    "Consider expanding similarity criteria for better transfer learning"
                )

            # Analyze transferable patterns
            if transferable_patterns:
                avg_transfer_potential = sum(
                    p.transfer_potential for p in transferable_patterns
                ) / len(transferable_patterns)
                if avg_transfer_potential > 0.7:
                    recommendations.append(
                        "High transfer potential detected - consider implementing top patterns"
                    )
                elif avg_transfer_potential < 0.3:
                    recommendations.append(
                        "Low transfer potential - focus on store-specific optimizations"
                    )

            # Analyze target store performance
            if target_profile.avg_relevance_score_baseline < 0.6:
                recommendations.append(
                    "Focus on improving relevance scoring before transfer learning"
                )

            if target_profile.avg_response_time_baseline > 2.0:
                recommendations.append(
                    "Optimize response times before implementing transfer patterns"
                )

            # Add general recommendations
            if len(recommendations) == 0:
                recommendations.append(
                    "Monitor transfer learning performance regularly"
                )
                recommendations.append("Implement A/B testing for transfer patterns")

            return recommendations

        except Exception as e:
            logger.error(f"Error generating transfer recommendations: {e}")
            return ["Monitor transfer learning performance regularly"]

    def _calculate_transfer_confidence(
        self,
        similar_stores: List[StoreSimilarity],
        transferable_patterns: List[TransferablePattern],
    ) -> float:
        """
        Calculate overall confidence score for transfer learning.

        Args:
            similar_stores: List of similar stores
            transferable_patterns: List of transferable patterns

        Returns:
            Confidence score between 0.0 and 1.0
        """
        try:
            confidence_factors = []

            # Similarity confidence
            if similar_stores:
                avg_similarity_confidence = sum(
                    s.confidence_score for s in similar_stores
                ) / len(similar_stores)
                confidence_factors.append(avg_similarity_confidence)

            # Pattern confidence
            if transferable_patterns:
                avg_pattern_confidence = sum(
                    p.confidence_score for p in transferable_patterns
                ) / len(transferable_patterns)
                confidence_factors.append(avg_pattern_confidence)

            # Pattern count factor
            pattern_count_factor = min(len(transferable_patterns) / 10.0, 1.0)
            confidence_factors.append(pattern_count_factor)

            return (
                sum(confidence_factors) / len(confidence_factors)
                if confidence_factors
                else 0.5
            )

        except Exception as e:
            logger.error(f"Error calculating transfer confidence: {e}")
            return 0.5

    # Comprehensive Analysis

    def analyze_store_performance(self, store_id: str) -> Dict[str, Any]:
        """
        Perform comprehensive store performance analysis.

        Args:
            store_id: Store ID

        Returns:
            Comprehensive performance analysis
        """
        try:
            logger.info(f"Analyzing store performance for {store_id}")

            # Get store profile
            profile = self.get_store_profile(store_id)
            if not profile:
                return {"store_id": store_id, "error": "Store profile not found"}

            # Get benchmark history
            history = self.get_benchmark_history(store_id, limit=10)

            # Get similar stores
            similar_stores = self.find_similar_stores(store_id, limit=5)

            # Get transfer recommendations
            transfer_recommendations = self.generate_transfer_recommendations(store_id)

            return {
                "store_id": store_id,
                "profile": {
                    "product_count": profile.product_count,
                    "avg_response_time_baseline": profile.avg_response_time_baseline,
                    "avg_relevance_score_baseline": profile.avg_relevance_score_baseline,
                    "avg_price_coherence": profile.avg_price_coherence,
                    "avg_diversity_score": profile.avg_diversity_score,
                    "avg_conversion_potential": profile.avg_conversion_potential,
                },
                "benchmark_history": {
                    "total_entries": len(history),
                    "recent_performance": history[0] if history else None,
                    "trend": self.benchmark_history_manager._calculate_trend(history),
                },
                "similar_stores": [
                    {
                        "store_id": s.store2_id,
                        "similarity_score": s.similarity_score,
                        "confidence_score": s.confidence_score,
                    }
                    for s in similar_stores
                ],
                "transfer_recommendations": transfer_recommendations,
                "recommendations": self._generate_comprehensive_recommendations(
                    profile, history, similar_stores
                ),
            }

        except Exception as e:
            logger.error(f"Error analyzing store performance for {store_id}: {e}")
            return {
                "store_id": store_id,
                "error": f"Error analyzing store performance: {e}",
            }

    def _generate_comprehensive_recommendations(
        self,
        profile: StoreProfile,
        history: List[Dict[str, Any]],
        similar_stores: List[StoreSimilarity],
    ) -> List[str]:
        """
        Generate comprehensive recommendations based on all available data.

        Args:
            profile: Store profile
            history: Benchmark history
            similar_stores: Similar stores

        Returns:
            List of comprehensive recommendations
        """
        try:
            recommendations = []

            # Performance-based recommendations
            if profile.avg_relevance_score_baseline < 0.6:
                recommendations.append("Improve relevance scoring algorithm")

            if profile.avg_response_time_baseline > 2.0:
                recommendations.append(
                    "Optimize response times through caching and indexing"
                )

            if profile.avg_price_coherence < 0.5:
                recommendations.append("Improve price coherence across categories")

            if profile.avg_diversity_score < 0.4:
                recommendations.append("Increase product diversity")

            # History-based recommendations
            if history:
                recent_entry = history[0]
                if recent_entry["avg_success_rate"] < 0.7:
                    recommendations.append("Focus on improving query success rates")

            # Transfer learning recommendations
            if similar_stores:
                avg_similarity = sum(s.similarity_score for s in similar_stores) / len(
                    similar_stores
                )
                if avg_similarity > 0.7:
                    recommendations.append(
                        "Consider implementing transfer learning from similar stores"
                    )

            # Add general recommendations
            if len(recommendations) == 0:
                recommendations.append("Monitor performance metrics regularly")
                recommendations.append("Implement A/B testing for optimizations")

            return recommendations

        except Exception as e:
            logger.error(f"Error generating comprehensive recommendations: {e}")
            return ["Monitor performance metrics regularly"]
