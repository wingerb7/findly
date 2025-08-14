#!/usr/bin/env python3
"""
Transfer Learning Module - Backward Compatibility Layer

This module provides backward compatibility for the old transfer_learning interface.
It now uses the new consolidated knowledge_base module under the hood.
"""

import logging
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from .knowledge_base import KnowledgeBaseOrchestrator

logger = logging.getLogger(__name__)

# Initialize the orchestrator
_orchestrator = KnowledgeBaseOrchestrator()


@dataclass
class TransferRecommendation:
    """Transfer recommendation data structure for backward compatibility."""

    pattern_type: str
    pattern_description: str
    source_stores: List[str]
    expected_improvement: float
    confidence: float
    implementation_steps: List[str]
    risk_level: str


class TransferLearningEngine:
    """
    Transfer Learning Engine - Backward Compatibility Class

    This class provides backward compatibility for the old TransferLearningEngine interface.
    It now uses the new KnowledgeBaseOrchestrator under the hood.
    """

    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize the transfer learning engine.

        Args:
            db_path: Database path (ignored, kept for compatibility)
        """
        self.orchestrator = _orchestrator
        logger.info("TransferLearningEngine initialized (backward compatibility)")

    def find_similar_stores(
        self, target_store_id: str, limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Find stores similar to the target store.

        Args:
            target_store_id: Target store ID
            limit: Maximum number of similar stores to return

        Returns:
            List of similar stores with similarity scores
        """
        try:
            return self.orchestrator.find_similar_stores(target_store_id, limit)
        except Exception as e:
            logger.error(f"Error finding similar stores: {e}")
            return []

    def generate_transfer_recommendations(
        self, target_store_id: str
    ) -> List[TransferRecommendation]:
        """
        Generate transfer recommendations for a store.

        Args:
            target_store_id: Target store ID

        Returns:
            List of transfer recommendations
        """
        try:
            recommendations_data = self.orchestrator.generate_transfer_recommendations(
                target_store_id
            )

            # Convert to TransferRecommendation objects for backward compatibility
            recommendations = []
            for rec_data in recommendations_data:
                recommendation = TransferRecommendation(
                    pattern_type=rec_data.get("pattern_type", ""),
                    pattern_description=rec_data.get("pattern_description", ""),
                    source_stores=rec_data.get("source_stores", []),
                    expected_improvement=rec_data.get("expected_improvement", 0.0),
                    confidence=rec_data.get("confidence", 0.0),
                    implementation_steps=rec_data.get("implementation_steps", []),
                    risk_level=rec_data.get("risk_level", "medium"),
                )
                recommendations.append(recommendation)

            return recommendations
        except Exception as e:
            logger.error(f"Error generating transfer recommendations: {e}")
            return []

    def apply_transfer_recommendations(
        self, target_store_id: str, recommendations: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Apply transfer recommendations to a store.

        Args:
            target_store_id: Target store ID
            recommendations: List of recommendations to apply

        Returns:
            Dictionary with application results
        """
        try:
            return self.orchestrator.apply_transfer_recommendations(
                target_store_id, recommendations
            )
        except Exception as e:
            logger.error(f"Error applying transfer recommendations: {e}")
            return {"error": str(e)}

    def get_transfer_statistics(self) -> Dict[str, Any]:
        """
        Get transfer learning statistics.

        Returns:
            Dictionary with transfer learning statistics
        """
        try:
            return self.orchestrator.get_transfer_statistics()
        except Exception as e:
            logger.error(f"Error getting transfer statistics: {e}")
            return {}


# Backward compatibility functions
def find_similar_stores(target_store_id: str, limit: int = 5) -> List[Dict[str, Any]]:
    """
    Find stores similar to the target store.

    Args:
        target_store_id: Target store ID
        limit: Maximum number of similar stores to return

    Returns:
        List of similar stores with similarity scores
    """
    return _orchestrator.find_similar_stores(target_store_id, limit)


def generate_transfer_recommendations(target_store_id: str) -> List[Dict[str, Any]]:
    """
    Generate transfer recommendations for a store.

    Args:
        target_store_id: Target store ID

    Returns:
        List of transfer recommendations
    """
    return _orchestrator.generate_transfer_recommendations(target_store_id)


def apply_transfer_recommendations(
    target_store_id: str, recommendations: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Apply transfer recommendations to a store.

    Args:
        target_store_id: Target store ID
        recommendations: List of recommendations to apply

    Returns:
        Dictionary with application results
    """
    return _orchestrator.apply_transfer_recommendations(
        target_store_id, recommendations
    )


# Export the orchestrator for advanced usage
TransferLearningOrchestrator = KnowledgeBaseOrchestrator
