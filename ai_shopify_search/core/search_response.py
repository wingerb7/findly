#!/usr/bin/env python3
"""
Search Response - Builds output response structures.
Handles the creation of standardized search response formats.
"""

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class SearchResponseBuilder:
    """Builds standardized search response structures."""

    def __init__(self):
        self.logger = logger

    def create_empty_response(
        self, query: str, page: int, limit: int
    ) -> Dict[str, Any]:
        """Create an empty response when no results are found."""
        return {
            "results": [],
            "pagination": {
                "page": page,
                "limit": limit,
                "total": 0,
                "total_pages": 0,
                "has_next": False,
                "has_prev": False,
            },
            "search_type": "ai",
            "query": query,
            "fallback_used": False,
            "result_count": 0,
        }

    def create_error_response(
        self, query: str, error: str, page: int, limit: int
    ) -> Dict[str, Any]:
        """Create an error response when search fails."""
        return {
            "results": [],
            "pagination": {
                "page": page,
                "limit": limit,
                "total": 0,
                "total_pages": 0,
                "has_next": False,
                "has_prev": False,
            },
            "search_type": "ai_error",
            "query": query,
            "fallback_used": False,
            "error": error,
            "result_count": 0,
        }

    def create_response(
        self,
        query: str,
        results: List[Dict[str, Any]],
        total_count: int,
        page: int,
        limit: int,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        fallback_used: bool = False,
        similarity_threshold: float = 0.7,
    ) -> Dict[str, Any]:
        """Create a complete search response with pagination."""
        total_pages = (total_count + limit - 1) // limit if total_count > 0 else 0

        return {
            "results": results,
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total_count,
                "total_pages": total_pages,
                "has_next": page < total_pages,
                "has_prev": page > 1,
            },
            "search_type": "ai",
            "query": query,
            "fallback_used": fallback_used,
            "result_count": len(results),
            "filters": {
                "min_price": min_price,
                "max_price": max_price,
                "similarity_threshold": similarity_threshold,
            },
        }

    def create_fallback_response(
        self,
        query: str,
        results: List[Dict[str, Any]],
        total_count: int,
        page: int,
        limit: int,
        fallback_type: str = "text",
    ) -> Dict[str, Any]:
        """Create a response for fallback search results."""
        total_pages = (total_count + limit - 1) // limit if total_count > 0 else 0

        return {
            "results": results,
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total_count,
                "total_pages": total_pages,
                "has_next": page < total_pages,
                "has_prev": page > 1,
            },
            "search_type": f"{fallback_type}_fallback",
            "query": query,
            "fallback_used": True,
            "result_count": len(results),
            "fallback_info": {
                "type": fallback_type,
                "reason": f"Primary search failed, using {fallback_type} fallback",
            },
        }

    def create_partial_response(
        self,
        query: str,
        results: List[Dict[str, Any]],
        total_count: int,
        page: int,
        limit: int,
        partial_reason: str,
    ) -> Dict[str, Any]:
        """Create a response for partial results."""
        total_pages = (total_count + limit - 1) // limit if total_count > 0 else 0

        return {
            "results": results,
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total_count,
                "total_pages": total_pages,
                "has_next": page < total_pages,
                "has_prev": page > 1,
            },
            "search_type": "ai_partial",
            "query": query,
            "fallback_used": False,
            "result_count": len(results),
            "partial_info": {"reason": partial_reason, "complete": False},
        }

    def format_product_result(
        self, product: Any, similarity: float = 0.5, search_type: str = "ai"
    ) -> Dict[str, Any]:
        """Format a single product result."""
        # Ensure image_url is always included, even if None - DEFENSIVE: Handle missing columns
        image_url = None
        try:
            if hasattr(product, "image_url"):
                image_url = product.image_url
        except Exception:
            logger.debug(
                f"⚠️ [RESPONSE] image_url not available for product {getattr(product, 'id', 'unknown')}"
            )

        return {
            "id": getattr(product, "id", None),
            "shopify_id": getattr(product, "shopify_id", None),
            "title": getattr(product, "title", ""),
            "description": getattr(product, "description", None),
            "price": (
                float(getattr(product, "price", 0))
                if getattr(product, "price", None)
                else None
            ),
            "image_url": image_url,  # Will be None if column doesn't exist
            "vendor": getattr(product, "vendor", None),
            "product_type": getattr(product, "product_type", None),
            "tags": (
                getattr(product, "tags", []) if getattr(product, "tags", None) else []
            ),
            "similarity": float(similarity) if similarity else 0.0,
            "search_type": search_type,
        }

    def add_metadata_to_response(
        self, response: Dict[str, Any], metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Add metadata to an existing response."""
        response["metadata"] = metadata
        return response

    def create_aggregated_response(
        self,
        query: str,
        results: List[Dict[str, Any]],
        total_count: int,
        page: int,
        limit: int,
        aggregations: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Create a response with aggregations."""
        base_response = self.create_response(query, results, total_count, page, limit)
        base_response["aggregations"] = aggregations
        return base_response

    def create_suggestions_response(
        self, query: str, suggestions: List[str], original_results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Create a response with search suggestions."""
        return {
            "results": original_results,
            "suggestions": suggestions,
            "query": query,
            "search_type": "ai_with_suggestions",
            "result_count": len(original_results),
        }
