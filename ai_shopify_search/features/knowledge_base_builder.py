#!/usr/bin/env python3
"""
Knowledge Base Builder Module - Backward Compatibility Layer

This module provides backward compatibility for the old knowledge_base_builder interface.
It now uses the new consolidated knowledge_base module under the hood.
"""

import logging
from typing import Any, Dict, List, Optional

from .knowledge_base import KnowledgeBaseOrchestrator

logger = logging.getLogger(__name__)

# Initialize the orchestrator
_orchestrator = KnowledgeBaseOrchestrator()


class KnowledgeBaseBuilder:
    """
    Knowledge Base Builder - Backward Compatibility Class

    This class provides backward compatibility for the old KnowledgeBaseBuilder interface.
    It now uses the new KnowledgeBaseOrchestrator under the hood.
    """

    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize the knowledge base builder.

        Args:
            db_path: Database path (ignored, kept for compatibility)
        """
        self.orchestrator = _orchestrator
        logger.info("KnowledgeBaseBuilder initialized (backward compatibility)")

    def build_knowledge_base(
        self, store_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Build knowledge base for a specific store or all stores.

        Args:
            store_id: Optional store ID to build for specific store

        Returns:
            List of knowledge base entries
        """
        try:
            if store_id:
                return self.orchestrator.build_store_knowledge_base(store_id)
            else:
                return self.orchestrator.build_all_knowledge_bases()
        except Exception as e:
            logger.error(f"Error building knowledge base: {e}")
            return []

    def get_store_insights(self, store_id: str) -> Dict[str, Any]:
        """
        Get insights for a specific store.

        Args:
            store_id: Store ID

        Returns:
            Dictionary with store insights
        """
        try:
            return self.orchestrator.get_store_insights(store_id)
        except Exception as e:
            logger.error(f"Error getting store insights: {e}")
            return {}

    def update_knowledge_base(self, store_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Update knowledge base with new data.

        Args:
            store_id: Optional store ID to update for specific store

        Returns:
            Dictionary with update results
        """
        try:
            if store_id:
                return self.orchestrator.update_store_knowledge_base(store_id)
            else:
                return self.orchestrator.update_all_knowledge_bases()
        except Exception as e:
            logger.error(f"Error updating knowledge base: {e}")
            return {"error": str(e)}

    def get_knowledge_base_stats(self) -> Dict[str, Any]:
        """
        Get knowledge base statistics.

        Returns:
            Dictionary with knowledge base statistics
        """
        try:
            return self.orchestrator.get_knowledge_base_stats()
        except Exception as e:
            logger.error(f"Error getting knowledge base stats: {e}")
            return {}


# Backward compatibility functions
def build_knowledge_base(store_id: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Build knowledge base for a specific store or all stores.

    Args:
        store_id: Optional store ID to build for specific store

    Returns:
        List of knowledge base entries
    """
    return _orchestrator.build_knowledge_base(store_id)


def get_store_insights(store_id: str) -> Dict[str, Any]:
    """
    Get insights for a specific store.

    Args:
        store_id: Store ID

    Returns:
        Dictionary with store insights
    """
    return _orchestrator.get_store_insights(store_id)


def update_knowledge_base(store_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Update knowledge base with new data.

    Args:
        store_id: Optional store ID to update for specific store

    Returns:
        Dictionary with update results
    """
    return _orchestrator.update_knowledge_base(store_id)


# Export the orchestrator for advanced usage
KnowledgeBaseOrchestrator = KnowledgeBaseOrchestrator
