#!/usr/bin/env python3
"""
Search Logging - Logic for logging and analytics.
Handles search analytics tracking and logging operations.
"""

import logging
from typing import Any, Dict, List, Optional

from ai_shopify_search.utils.privacy.privacy_utils import sanitize_log_data

logger = logging.getLogger(__name__)


class SearchLogging:
    """Handles search logging and analytics tracking."""

    def __init__(self, analytics_service):
        self.analytics_service = analytics_service
        self.logger = logger

    async def track_search_analytics(
        self,
        query: str,
        result_count: int,
        total_count: int,
        search_time: float,
        user_agent: Optional[str] = None,
        ip_address: Optional[str] = None,
        fallback_used: bool = False,
        *,
        db=None,
        page: int = 1,
        limit: int = 25,
        search_type: str = "ai",
        filters: Optional[Dict[str, Any]] = None,
        cache_hit: bool = False,
    ):
        """Track search analytics with privacy protection (adapter to AnalyticsService)."""
        try:
            if self.analytics_service:
                # Sanitize sensitive data
                sanitized_query = sanitize_log_data(query)
                sanitized_user_agent = (
                    sanitize_log_data(user_agent) if user_agent else None
                )
                sanitized_ip = sanitize_log_data(ip_address) if ip_address else None

                # Prepare filters object
                safe_filters: Dict[str, Any] = filters or {}

                # Call AnalyticsService with expected signature
                await self.analytics_service.track_search(
                    db=db,
                    query=sanitized_query,
                    search_type=search_type,
                    filters=safe_filters,
                    results_count=result_count,
                    page=page,
                    limit=limit,
                    response_time_ms=float(search_time) * 1000.0,
                    cache_hit=cache_hit,
                    user_agent=sanitized_user_agent,
                    ip_address=sanitized_ip,
                )
                logger.debug(
                    f"📊 [ANALYTICS] Tracked search: '{sanitized_query}', Results: {result_count}"
                )
            else:
                logger.debug(f"📊 [ANALYTICS] Analytics service not available")
        except Exception as e:
            logger.warning(f"⚠️ [ANALYTICS] Failed to track search analytics: {e}")

    def log_search_start(self, query: str, page: int, limit: int, **kwargs):
        """Log search start with relevant parameters."""
        logger.info(f"🔍 [SEARCH START] Query: '{query}', Page: {page}, Limit: {limit}")
        if kwargs.get("store_id"):
            logger.info(f"🏪 [SEARCH] Store ID: {kwargs['store_id']}")
        if kwargs.get("min_price") or kwargs.get("max_price"):
            logger.info(
                f"💰 [SEARCH] Price range: {kwargs.get('min_price')} - {kwargs.get('max_price')}"
            )

    def log_search_complete(
        self, query: str, result_count: int, total_count: int, search_time: float
    ):
        """Log search completion with results summary."""
        logger.info(
            f"✅ [SEARCH COMPLETE] Query: '{query}', Results: {result_count}/{total_count}, Time: {search_time:.2f}s"
        )

    def log_search_error(self, query: str, error: str, **kwargs):
        """Log search errors with context."""
        logger.error(f"❌ [SEARCH ERROR] Query: '{query}', Error: {error}")
        if kwargs:
            logger.error(f"❌ [SEARCH ERROR] Context: {kwargs}")

    def log_vector_search_start(self, query: str, similarity_threshold: float):
        """Log vector search start."""
        logger.info(
            f"🎯 [VECTOR SEARCH] Starting vector search for query: '{query}' with threshold: {similarity_threshold}"
        )

    def log_vector_search_complete(
        self, query: str, result_count: int, similarity_threshold: float
    ):
        """Log vector search completion."""
        logger.info(
            f"✅ [VECTOR SEARCH] Completed vector search for query: '{query}', Results: {result_count}, Threshold: {similarity_threshold}"
        )

    def log_fallback_triggered(self, query: str, fallback_type: str, reason: str):
        """Log when fallback is triggered."""
        logger.warning(
            f"🔄 [FALLBACK] Triggered {fallback_type} fallback for query: '{query}', Reason: {reason}"
        )

    def log_database_session_info(self, db: Any, operation: str):
        """Log database session information for debugging."""
        try:
            db_url = (
                str(db.bind.url)
                if hasattr(db, "bind") and hasattr(db.bind, "url")
                else "Unknown"
            )
            logger.debug(
                f"🔍 [DB SESSION] {operation} - Database: {db_url}, Type: {type(db)}, ID: {id(db)}"
            )
        except Exception as e:
            logger.debug(
                f"🔍 [DB SESSION] {operation} - Could not get database info: {e}"
            )

    def log_schema_inspection(self, db: Any):
        """Log database schema inspection results."""
        try:
            from sqlalchemy import inspect

            inspector = inspect(db.bind)
            tables = inspector.get_table_names()
            logger.debug(f"🔍 [SCHEMA] Available tables: {tables}")

            if "products" in tables:
                columns = inspector.get_columns("products")
                column_names = [col["name"] for col in columns]
                logger.debug(f"🔍 [SCHEMA] Products table columns: {column_names}")

                # Check specifically for image_url
                if "image_url" in column_names:
                    logger.debug(f"✅ [SCHEMA] image_url column found in database")
                else:
                    logger.warning(f"⚠️ [SCHEMA] image_url column NOT found in database")
            else:
                logger.warning(f"⚠️ [SCHEMA] Products table not found in database")

        except Exception as e:
            logger.warning(f"⚠️ [SCHEMA] Could not inspect database schema: {e}")

    def log_embedding_generation(
        self, query: str, success: bool, error: Optional[str] = None
    ):
        """Log embedding generation attempts."""
        if success:
            logger.info(
                f"🎯 [EMBEDDING] Successfully generated embedding for query: '{query}'"
            )
        else:
            logger.error(
                f"❌ [EMBEDDING] Failed to generate embedding for query: '{query}', Error: {error}"
            )

    def log_search_performance(
        self, query: str, search_time: float, result_count: int, search_type: str
    ):
        """Log search performance metrics."""
        logger.info(
            f"⚡ [PERFORMANCE] {search_type} search completed in {search_time:.2f}s for query: '{query}', Results: {result_count}"
        )

    def log_cache_operation(self, operation: str, key: str, success: bool):
        """Log cache operations."""
        if success:
            logger.debug(f"💾 [CACHE] {operation} successful for key: {key}")
        else:
            logger.debug(f"💾 [CACHE] {operation} failed for key: {key}")

    def log_user_interaction(
        self, user_id: Optional[str], action: str, query: str, **kwargs
    ):
        """Log user interactions for analytics."""
        sanitized_query = sanitize_log_data(query)
        logger.info(
            f"👤 [USER] User {user_id or 'anonymous'} performed {action} with query: '{sanitized_query}'"
        )
        if kwargs:
            logger.debug(f"👤 [USER] Additional context: {kwargs}")
