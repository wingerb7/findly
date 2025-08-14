#!/usr/bin/env python3
"""
Store Profile Module - Backward Compatibility Layer

This module provides backward compatibility for the old store_profile interface.
It now uses the new modular store_profile structure under the hood.
"""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

from .store_profile import (
    PerformanceMetrics,
    SearchCharacteristics,
    StoreCharacteristics,
    StoreInsight,
    StoreProfile,
    StoreProfileOrchestrator,
    StoreSimilarity,
)

logger = logging.getLogger(__name__)

# Initialize the orchestrator
_orchestrator = StoreProfileOrchestrator()


class StoreProfileGenerator:
    """
    Store Profile Generator - Backward Compatibility Class

    This class provides backward compatibility for the old StoreProfileGenerator interface.
    It now uses the new modular store_profile structure under the hood.
    """

    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize the store profile generator.

        Args:
            db_path: Database path (optional)
        """
        try:
            self.orchestrator = (
                StoreProfileOrchestrator(db_path) if db_path else _orchestrator
            )
            logger.info("StoreProfileGenerator initialized (backward compatibility)")
        except Exception as e:
            logger.error(f"Failed to initialize StoreProfileGenerator: {e}")
            self.orchestrator = None

    def generate_store_profile(self, store_id: str) -> Optional[StoreProfile]:
        """
        Generate a comprehensive store profile.

        Args:
            store_id: Store ID to generate profile for

        Returns:
            StoreProfile or None if failed
        """
        try:
            if not self.orchestrator:
                return None

            return self.orchestrator.generate_store_profile(store_id)
        except Exception as e:
            logger.error(f"Error generating store profile: {e}")
            return None

    def get_store_profile(self, store_id: str) -> Optional[StoreProfile]:
        """
        Get an existing store profile.

        Args:
            store_id: Store ID to get profile for

        Returns:
            StoreProfile or None if not found
        """
        try:
            if not self.orchestrator:
                return None

            return self.orchestrator.get_store_profile(store_id)
        except Exception as e:
            logger.error(f"Error getting store profile: {e}")
            return None

    def find_similar_stores(
        self, target_store_id: str, limit: int = 5
    ) -> List[StoreSimilarity]:
        """
        Find stores similar to the target store.

        Args:
            target_store_id: Target store ID
            limit: Maximum number of similar stores to return

        Returns:
            List of similar stores
        """
        try:
            if not self.orchestrator:
                return []

            return self.orchestrator.find_similar_stores(target_store_id, limit)
        except Exception as e:
            logger.error(f"Error finding similar stores: {e}")
            return []

    def generate_insights(self, store_id: str) -> List[StoreInsight]:
        """
        Generate insights for a store.

        Args:
            store_id: Store ID to generate insights for

        Returns:
            List of store insights
        """
        try:
            if not self.orchestrator:
                return []

            return self.orchestrator.generate_insights(store_id)
        except Exception as e:
            logger.error(f"Error generating insights: {e}")
            return []

    def export_store_profile(
        self, store_id: str, output_path: Optional[str] = None
    ) -> str:
        """
        Export store profile to file.

        Args:
            store_id: Store ID to export
            output_path: Optional output path

        Returns:
            Path to exported file
        """
        try:
            if not self.orchestrator:
                return ""

            return self.orchestrator.export_store_profile(store_id, output_path)
        except Exception as e:
            logger.error(f"Error exporting store profile: {e}")
            return ""

    def get_profile_summary(self, store_id: str) -> Dict[str, Any]:
        """
        Get a summary of the store profile.

        Args:
            store_id: Store ID to get summary for

        Returns:
            Dictionary with profile summary
        """
        try:
            if not self.orchestrator:
                return {}

            return self.orchestrator.get_profile_summary(store_id)
        except Exception as e:
            logger.error(f"Error getting profile summary: {e}")
            return {}


# Backward compatibility functions
def generate_store_profile(store_id: str) -> Optional[StoreProfile]:
    """
    Generate a comprehensive store profile.

    Args:
        store_id: Store ID to generate profile for

    Returns:
        StoreProfile or None if failed
    """
    generator = StoreProfileGenerator()
    return generator.generate_store_profile(store_id)


def get_store_profile(store_id: str) -> Optional[StoreProfile]:
    """
    Get an existing store profile.

    Args:
        store_id: Store ID to get profile for

    Returns:
        StoreProfile or None if not found
    """
    generator = StoreProfileGenerator()
    return generator.get_store_profile(store_id)


def find_similar_stores(target_store_id: str, limit: int = 5) -> List[StoreSimilarity]:
    """
    Find stores similar to the target store.

    Args:
        target_store_id: Target store ID
        limit: Maximum number of similar stores to return

    Returns:
        List of similar stores
    """
    generator = StoreProfileGenerator()
    return generator.find_similar_stores(target_store_id, limit)


def generate_insights(store_id: str) -> List[StoreInsight]:
    """
    Generate insights for a store.

    Args:
        store_id: Store ID to generate insights for

    Returns:
        List of store insights
    """
    generator = StoreProfileGenerator()
    return generator.generate_insights(store_id)


# Export the main class for advanced usage
__all__ = [
    "StoreProfileGenerator",
    "StoreProfile",
    "StoreCharacteristics",
    "PerformanceMetrics",
    "SearchCharacteristics",
    "StoreSimilarity",
    "StoreInsight",
    "generate_store_profile",
    "get_store_profile",
    "find_similar_stores",
    "generate_insights",
]
