#!/usr/bin/env python3
"""
Transfer Learning Orchestrator Module

This module provides the main orchestration functionality for transfer learning.
It coordinates all transfer learning operations and provides a unified interface.
"""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

from .pattern_extractor import PatternExtractor
from .recommendation_generator import RecommendationGenerator, TransferRecommendation
from .similarity_calculator import StoreSimilarity
from .store_similarity_analyzer import StoreSimilarityAnalyzer
from .transfer_applicator import TransferApplicator

logger = logging.getLogger(__name__)


class TransferLearningOrchestrator:
    """
    Main orchestrator for transfer learning operations.

    Coordinates all transfer learning components and provides
    a unified interface for transfer learning functionality.
    """

    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize the transfer learning orchestrator.

        Args:
            db_path: Path to the database (optional)
        """
        self.store_similarity_analyzer = (
            StoreSimilarityAnalyzer(db_path) if db_path else StoreSimilarityAnalyzer()
        )
        self.pattern_extractor = PatternExtractor()
        self.recommendation_generator = RecommendationGenerator()
        self.transfer_applicator = (
            TransferApplicator(db_path) if db_path else TransferApplicator()
        )

        logger.info("Initialized TransferLearningOrchestrator")

    def generate_transfer_recommendations(
        self, target_store_id: str, limit: int = 5
    ) -> List[TransferRecommendation]:
        """
        Generate transfer recommendations for a target store.

        Args:
            target_store_id: Target store ID
            limit: Maximum number of similar stores to consider

        Returns:
            List of transfer recommendations
        """
        try:
            logger.info(
                f"Generating transfer recommendations for store {target_store_id}"
            )

            # Step 1: Find similar stores
            similar_stores = self.store_similarity_analyzer.find_similar_stores(
                target_store_id, limit
            )
            if not similar_stores:
                logger.warning(f"No similar stores found for {target_store_id}")
                return []

            # Step 2: Extract patterns from similar stores
            all_patterns = []
            for similar_store in similar_stores:
                source_store_id = similar_store.store_id_2
                source_profile = self.store_similarity_analyzer._get_target_profile(
                    source_store_id
                )
                if source_profile:
                    patterns = self.pattern_extractor.extract_transferable_patterns(
                        source_store_id, source_profile
                    )
                    all_patterns.extend(patterns)

            if not all_patterns:
                logger.warning(f"No transferable patterns found for {target_store_id}")
                return []

            # Step 3: Generate recommendations
            recommendations = (
                self.recommendation_generator.generate_transfer_recommendations(
                    target_store_id, similar_stores, all_patterns
                )
            )

            logger.info(
                f"Generated {len(recommendations)} recommendations for store {target_store_id}"
            )
            return recommendations

        except Exception as e:
            logger.error(
                f"Error generating transfer recommendations for {target_store_id}: {e}"
            )
            return []

    def apply_transfer_recommendations(
        self, target_store_id: str, recommendations: List[TransferRecommendation]
    ) -> Dict[str, Any]:
        """
        Apply transfer recommendations to a target store.

        Args:
            target_store_id: Target store ID
            recommendations: List of transfer recommendations

        Returns:
            Application results
        """
        try:
            logger.info(
                f"Applying {len(recommendations)} recommendations to store {target_store_id}"
            )

            results = self.transfer_applicator.apply_transfer_recommendations(
                target_store_id, recommendations
            )

            logger.info(
                f"Applied {results['total_applied']} recommendations to store {target_store_id}"
            )
            return results

        except Exception as e:
            logger.error(
                f"Error applying transfer recommendations to {target_store_id}: {e}"
            )
            return {
                "target_store_id": target_store_id,
                "error": str(e),
                "applied_recommendations": [],
                "failed_recommendations": [],
                "total_applied": 0,
                "total_failed": len(recommendations),
                "application_timestamp": datetime.now().isoformat(),
            }

    def find_similar_stores(
        self, target_store_id: str, limit: int = 5
    ) -> List[StoreSimilarity]:
        """
        Find similar stores for a target store.

        Args:
            target_store_id: Target store ID
            limit: Maximum number of similar stores to return

        Returns:
            List of store similarities
        """
        try:
            return self.store_similarity_analyzer.find_similar_stores(
                target_store_id, limit
            )
        except Exception as e:
            logger.error(f"Error finding similar stores for {target_store_id}: {e}")
            return []

    def get_transfer_history(self, store_id: str) -> List[Dict[str, Any]]:
        """
        Get transfer history for a store.

        Args:
            store_id: Store ID

        Returns:
            List of transfer applications
        """
        try:
            return self.transfer_applicator.get_transfer_history(store_id)
        except Exception as e:
            logger.error(f"Error getting transfer history for {store_id}: {e}")
            return []

    def get_similarity_summary(self, target_store_id: str) -> Dict[str, Any]:
        """
        Get similarity summary for a target store.

        Args:
            target_store_id: Target store ID

        Returns:
            Similarity summary
        """
        try:
            return self.store_similarity_analyzer.get_similarity_summary(
                target_store_id
            )
        except Exception as e:
            logger.error(f"Error getting similarity summary for {target_store_id}: {e}")
            return {
                "target_store_id": target_store_id,
                "error": str(e),
                "similar_stores_count": 0,
                "average_similarity": 0.0,
                "similarity_range": {"min": 0.0, "max": 0.0},
                "top_similarity_factors": {},
            }

    def analyze_similarity_factors(
        self, store1_id: str, store2_id: str
    ) -> Dict[str, float]:
        """
        Analyze similarity factors between two stores.

        Args:
            store1_id: First store ID
            store2_id: Second store ID

        Returns:
            Dictionary of similarity factors
        """
        try:
            return self.store_similarity_analyzer.analyze_similarity_factors(
                store1_id, store2_id
            )
        except Exception as e:
            logger.error(
                f"Error analyzing similarity factors between {store1_id} and {store2_id}: {e}"
            )
            return {}

    def extract_patterns_from_store(self, source_store_id: str) -> List[Any]:
        """
        Extract patterns from a specific store.

        Args:
            source_store_id: Source store ID

        Returns:
            List of transferable patterns
        """
        try:
            source_profile = self.store_similarity_analyzer._get_target_profile(
                source_store_id
            )
            if not source_profile:
                logger.warning(f"Store profile not found for {source_store_id}")
                return []

            patterns = self.pattern_extractor.extract_transferable_patterns(
                source_store_id, source_profile
            )
            logger.info(
                f"Extracted {len(patterns)} patterns from store {source_store_id}"
            )
            return patterns

        except Exception as e:
            logger.error(f"Error extracting patterns from store {source_store_id}: {e}")
            return []

    def get_comprehensive_analysis(self, target_store_id: str) -> Dict[str, Any]:
        """
        Get comprehensive analysis for a target store.

        Args:
            target_store_id: Target store ID

        Returns:
            Comprehensive analysis results
        """
        try:
            logger.info(
                f"Performing comprehensive analysis for store {target_store_id}"
            )

            # Get similarity summary
            similarity_summary = self.get_similarity_summary(target_store_id)

            # Find similar stores
            similar_stores = self.find_similar_stores(target_store_id)

            # Generate recommendations
            recommendations = self.generate_transfer_recommendations(target_store_id)

            # Get transfer history
            transfer_history = self.get_transfer_history(target_store_id)

            return {
                "target_store_id": target_store_id,
                "analysis_timestamp": datetime.now().isoformat(),
                "similarity_summary": similarity_summary,
                "similar_stores": [
                    {
                        "store_id": s.store_id_2,
                        "similarity_score": s.similarity_score,
                        "confidence": s.confidence,
                        "similarity_factors": s.similarity_factors,
                    }
                    for s in similar_stores
                ],
                "recommendations": [
                    {
                        "pattern_type": r.pattern_type,
                        "pattern_description": r.pattern_description,
                        "expected_improvement": r.expected_improvement,
                        "confidence": r.confidence,
                        "risk_level": r.risk_level,
                        "source_stores": r.source_stores,
                    }
                    for r in recommendations
                ],
                "transfer_history": transfer_history,
                "summary": {
                    "similar_stores_count": len(similar_stores),
                    "recommendations_count": len(recommendations),
                    "transfer_applications_count": len(transfer_history),
                    "average_similarity": similarity_summary.get(
                        "average_similarity", 0.0
                    ),
                },
            }

        except Exception as e:
            logger.error(
                f"Error performing comprehensive analysis for {target_store_id}: {e}"
            )
            return {
                "target_store_id": target_store_id,
                "error": str(e),
                "analysis_timestamp": datetime.now().isoformat(),
                "similarity_summary": {},
                "similar_stores": [],
                "recommendations": [],
                "transfer_history": [],
                "summary": {
                    "similar_stores_count": 0,
                    "recommendations_count": 0,
                    "transfer_applications_count": 0,
                    "average_similarity": 0.0,
                },
            }
