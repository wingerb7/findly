#!/usr/bin/env python3
"""
Embedding Configuration Manager for Findly

Provides dynamic configuration management for embedding weights and settings.
Allows runtime updates of embedding weights without code changes.
"""

import json
import logging
from typing import Any, Dict, Optional

from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker

from .config import DATABASE_URL, EMBEDDING_WEIGHTS

logger = logging.getLogger(__name__)


class EmbeddingConfigManager:
    """Manages embedding configuration dynamically."""

    def __init__(self):
        self.engine = create_engine(DATABASE_URL)
        self.Session = sessionmaker(bind=self.engine)
        self._weights_cache = None
        self._cache_timestamp = 0
        self._cache_ttl = 300  # 5 minutes cache

    def get_weights_for_store(self, store_id: str) -> Dict[str, Dict[str, float]]:
        """
        Get embedding weights for a specific store.

        Args:
            store_id: Store identifier

        Returns:
            Dictionary with category weights
        """
        try:
            # Try to get store-specific weights from database
            store_weights = self._get_store_weights_from_db(store_id)
            if store_weights:
                return store_weights

            # Fallback to default weights
            return EMBEDDING_WEIGHTS.copy()

        except Exception as e:
            logger.error(f"Error getting weights for store {store_id}: {e}")
            return EMBEDDING_WEIGHTS.copy()

    def update_weights_for_store(
        self, store_id: str, weights: Dict[str, Dict[str, float]]
    ) -> bool:
        """
        Update embedding weights for a specific store.

        Args:
            store_id: Store identifier
            weights: New weights configuration

        Returns:
            True if successful, False otherwise
        """
        try:
            session = self.Session()

            # Check if store settings exist
            result = session.execute(
                text("SELECT id FROM store_settings WHERE store_id = :store_id"),
                {"store_id": store_id},
            ).fetchone()

            if result:
                # Update existing settings
                session.execute(
                    text(
                        """
                        UPDATE store_settings 
                        SET embedding_weights = :weights, updated_at = NOW()
                        WHERE store_id = :store_id
                    """
                    ),
                    {"store_id": store_id, "weights": json.dumps(weights)},
                )
            else:
                # Create new settings
                session.execute(
                    text(
                        """
                        INSERT INTO store_settings (store_id, embedding_weights, created_at, updated_at)
                        VALUES (:store_id, :weights, NOW(), NOW())
                    """
                    ),
                    {"store_id": store_id, "weights": json.dumps(weights)},
                )

            session.commit()
            logger.info(f"Updated embedding weights for store {store_id}")

            # Clear cache
            self._weights_cache = None

            return True

        except SQLAlchemyError as e:
            logger.error(f"Database error updating weights for store {store_id}: {e}")
            session.rollback()
            return False
        finally:
            session.close()

    def reset_weights_for_store(self, store_id: str) -> bool:
        """
        Reset embedding weights for a store to defaults.

        Args:
            store_id: Store identifier

        Returns:
            True if successful, False otherwise
        """
        return self.update_weights_for_store(store_id, EMBEDDING_WEIGHTS.copy())

    def get_all_store_weights(self) -> Dict[str, Dict[str, Dict[str, float]]]:
        """
        Get embedding weights for all stores.

        Returns:
            Dictionary mapping store_id to weights
        """
        try:
            session = self.Session()

            result = session.execute(
                text(
                    "SELECT store_id, embedding_weights FROM store_settings WHERE embedding_weights IS NOT NULL"
                )
            ).fetchall()

            store_weights = {}
            for row in result:
                try:
                    weights = (
                        json.loads(row.embedding_weights)
                        if row.embedding_weights
                        else {}
                    )
                    store_weights[row.store_id] = weights
                except json.JSONDecodeError as e:
                    logger.warning(
                        f"Invalid JSON in weights for store {row.store_id}: {e}"
                    )
                    store_weights[row.store_id] = EMBEDDING_WEIGHTS.copy()

            return store_weights

        except SQLAlchemyError as e:
            logger.error(f"Database error getting all store weights: {e}")
            return {}
        finally:
            session.close()

    def _get_store_weights_from_db(
        self, store_id: str
    ) -> Optional[Dict[str, Dict[str, float]]]:
        """Get store weights from database."""
        try:
            session = self.Session()

            result = session.execute(
                text(
                    "SELECT embedding_weights FROM store_settings WHERE store_id = :store_id"
                ),
                {"store_id": store_id},
            ).fetchone()

            if result and result.embedding_weights:
                return json.loads(result.embedding_weights)

            return None

        except SQLAlchemyError as e:
            logger.error(f"Database error getting store weights: {e}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error for store {store_id}: {e}")
            return None
        finally:
            session.close()

    def validate_weights(self, weights: Dict[str, Dict[str, float]]) -> bool:
        """
        Validate embedding weights configuration.

        Args:
            weights: Weights configuration to validate

        Returns:
            True if valid, False otherwise
        """
        try:
            for category, category_weights in weights.items():
                if not isinstance(category_weights, dict):
                    logger.error(
                        f"Invalid category weights for {category}: not a dictionary"
                    )
                    return False

                if (
                    "image_weight" not in category_weights
                    or "text_weight" not in category_weights
                ):
                    logger.error(f"Missing weights for category {category}")
                    return False

                image_weight = category_weights["image_weight"]
                text_weight = category_weights["text_weight"]

                if not isinstance(image_weight, (int, float)) or not isinstance(
                    text_weight, (int, float)
                ):
                    logger.error(f"Invalid weight types for category {category}")
                    return False

                if abs(image_weight + text_weight - 1.0) > 0.01:
                    logger.error(
                        f"Weights for category {category} don't sum to 1.0: {image_weight} + {text_weight}"
                    )
                    return False

                if image_weight < 0 or text_weight < 0:
                    logger.error(f"Negative weights for category {category}")
                    return False

            return True

        except Exception as e:
            logger.error(f"Error validating weights: {e}")
            return False

    def get_weight_for_category(self, store_id: str, category: str) -> Dict[str, float]:
        """
        Get weights for a specific category in a store.

        Args:
            store_id: Store identifier
            category: Product category

        Returns:
            Dictionary with image_weight and text_weight
        """
        store_weights = self.get_weights_for_store(store_id)

        # Find matching category
        category_lower = category.lower()
        for cat_key, cat_weights in store_weights.items():
            if cat_key in category_lower or any(
                word in category_lower for word in cat_key.split()
            ):
                return cat_weights

        # Return default weights
        return store_weights.get("default", {"image_weight": 0.6, "text_weight": 0.4})


# Global instance
config_manager = EmbeddingConfigManager()


def get_embedding_weights(store_id: str, category: str = None) -> Dict[str, float]:
    """
    Convenience function to get embedding weights.

    Args:
        store_id: Store identifier
        category: Product category (optional)

    Returns:
        Dictionary with image_weight and text_weight
    """
    if category:
        return config_manager.get_weight_for_category(store_id, category)
    else:
        return config_manager.get_weights_for_store(store_id)["default"]


def update_embedding_weights(
    store_id: str, weights: Dict[str, Dict[str, float]]
) -> bool:
    """
    Convenience function to update embedding weights.

    Args:
        store_id: Store identifier
        weights: New weights configuration

    Returns:
        True if successful, False otherwise
    """
    return config_manager.update_weights_for_store(store_id, weights)
