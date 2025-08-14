#!/usr/bin/env python3
"""
Products Search Router

Handles all product search-related endpoints.
"""

import logging
import time
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ai_shopify_search.api.schemas import SearchResponse
from ai_shopify_search.core.database import get_db, get_store_db
from ai_shopify_search.core.metrics import metrics_collector
from ai_shopify_search.core.models import Product
from ai_shopify_search.core.rate_limiter import rate_limiter
from ai_shopify_search.services.service_factory import (
    get_facets_service,
    get_search_orchestrator,
)

from .products_schemas import SearchRequest

logger = logging.getLogger(__name__)
router = APIRouter()

# Constants
DEFAULT_PAGE = 1
DEFAULT_LIMIT = 25
DEFAULT_SIMILARITY_THRESHOLD = 0.7
MAX_LIMIT = 100
MIN_PAGE = 1
MIN_QUERY_LENGTH = 1


def _validate_search_request(request: SearchRequest) -> None:
    """
    Validate search request parameters.

    Args:
        request: SearchRequest object to validate

    Raises:
        HTTPException: If validation fails
    """
    if not request.query or len(request.query.strip()) < MIN_QUERY_LENGTH:
        raise HTTPException(
            status_code=400,
            detail=f"Query must be at least {MIN_QUERY_LENGTH} character long",
        )

    if request.page < MIN_PAGE:
        raise HTTPException(status_code=400, detail=f"Page must be at least {MIN_PAGE}")

    if request.limit > MAX_LIMIT:
        raise HTTPException(status_code=400, detail=f"Limit cannot exceed {MAX_LIMIT}")


def _check_rate_limit(client_ip: str) -> Dict[str, Any]:
    """
    Check rate limit for the client.

    Args:
        client_ip: Client IP address

    Returns:
        Rate limit information

    Raises:
        HTTPException: If rate limit exceeded
    """
    try:
        if not rate_limiter.check_rate_limit(client_ip):
            raise HTTPException(
                status_code=429, detail="Rate limit exceeded. Please try again later."
            )
        return {"rate_limit_ok": True}
    except Exception as e:
        logger.error(f"Rate limit check failed: {e}")
        return {"rate_limit_ok": True}  # Allow if rate limiter fails


async def _perform_ai_search(
    search_orchestrator,
    db: Session,
    request: SearchRequest,
    user_agent: Optional[str],
    ip_address: Optional[str],
) -> Optional[Dict[str, Any]]:
    """
    Perform AI-powered search.

    Args:
        search_orchestrator: Search orchestrator service
        db: Database session
        request: Search request
        user_agent: User agent
        ip_address: IP address

    Returns:
        Search results or None if failed
    """
    try:
        if not search_orchestrator:
            return None

        # Call the async search_products method
        results = await search_orchestrator.search_products(
            db=db,
            query=request.query,
            page=request.page,
            limit=request.limit,
            min_price=request.min_price,
            max_price=request.max_price,
            user_agent=user_agent,
            ip_address=ip_address,
            similarity_threshold=request.similarity_threshold,
            store_id=request.store_id,
            stacked_prompts=request.stacked_prompts,
        )

        return results
    except Exception as e:
        logger.error(f"AI search failed: {e}")
        return None


async def _perform_fuzzy_search(db: Session, request: SearchRequest) -> Dict[str, Any]:
    """
    Perform fuzzy search as fallback.

    Args:
        db: Database session
        request: Search request

    Returns:
        Search results
    """
    try:
        # Simple text-based search implementation
        query = request.query.lower()

        # Search in products table
        products_query = db.query(Product).filter(Product.status == "active")

        # Add text search conditions
        search_conditions = []
        search_conditions.append(Product.title.ilike(f"%{query}%"))
        search_conditions.append(Product.description.ilike(f"%{query}%"))
        search_conditions.append(Product.vendor.ilike(f"%{query}%"))
        search_conditions.append(Product.product_type.ilike(f"%{query}%"))

        # Combine conditions with OR
        products_query = products_query.filter(or_(*search_conditions))

        # Get total count
        total_count = products_query.count()

        # Apply pagination
        offset = (request.page - 1) * request.limit
        products = products_query.offset(offset).limit(request.limit).all()

        # Convert to response format
        results = []
        for product in products:
            results.append(
                {
                    "id": product.id,
                    "shopify_id": product.shopify_id,
                    "title": product.title,
                    "description": product.description,
                    "vendor": product.vendor,
                    "product_type": product.product_type,
                    "price": product.price,
                    "image_url": product.image_url,
                    "tags": product.tags,
                    "status": product.status,
                    "store_id": product.store_id,
                }
            )

        total_pages = (total_count + request.limit - 1) // request.limit

        return {
            "results": results,
            "total_count": total_count,
            "page": request.page,
            "limit": request.limit,
            "query": request.query,
            "fallback_used": True,
            "search_type": "fuzzy",
            "pagination": {
                "page": request.page,
                "limit": request.limit,
                "total": total_count,
                "total_pages": total_pages,
                "has_next": request.page < total_pages,
                "has_prev": request.page > 1,
            },
        }
    except Exception as e:
        logger.error(f"Fuzzy search failed: {e}")
        return {
            "results": [],
            "total_count": 0,
            "page": request.page,
            "limit": request.limit,
            "query": request.query,
            "fallback_used": True,
            "error": str(e),
            "pagination": {
                "page": request.page,
                "limit": request.limit,
                "total": 0,
                "total_pages": 0,
                "has_next": False,
                "has_prev": False,
            },
        }


@router.post("/search", response_model=SearchResponse)
async def search_products(
    request: SearchRequest,
    db: Session = Depends(get_db),
    user_agent: Optional[str] = Query(None),
    ip_address: Optional[str] = Query(None),
):
    """
    Search products with AI-powered search.

    Args:
        request: Search request
        db: Database session
        user_agent: User agent
        ip_address: IP address

    Returns:
        Search response
    """
    try:
        # Validate request
        _validate_search_request(request)

        # Check rate limit
        if ip_address:
            _check_rate_limit(ip_address)

        # Get AI search service
        search_orchestrator = await get_search_orchestrator()

        # Perform AI search
        results = await _perform_ai_search(
            search_orchestrator, db, request, user_agent, ip_address
        )

        if results:
            # Ensure pagination is included
            if "pagination" not in results:
                results["pagination"] = {
                    "page": request.page,
                    "limit": request.limit,
                    "total": len(results.get("results", [])),
                    "pages": (len(results.get("results", [])) + request.limit - 1)
                    // request.limit,
                }
            return SearchResponse(**results)

        # Fallback to fuzzy search
        fallback_results = await _perform_fuzzy_search(db, request)
        # Ensure pagination is included in fallback results
        if "pagination" not in fallback_results:
            fallback_results["pagination"] = {
                "page": request.page,
                "limit": request.limit,
                "total": len(fallback_results.get("results", [])),
                "pages": (len(fallback_results.get("results", [])) + request.limit - 1)
                // request.limit,
            }
        return SearchResponse(**fallback_results)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Search failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search")
async def search_products_get(
    query: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    limit: int = Query(25, ge=1, le=100),
    store_id: Optional[str] = Query(
        None, description="Store identifier for multi-store support"
    ),
    min_price: Optional[float] = Query(None),
    max_price: Optional[float] = Query(None),
    similarity_threshold: float = Query(
        0.7, ge=0.0, le=1.0, description="Similarity threshold for vector search"
    ),
    db: Session = Depends(get_db),
):
    """
    Search products with GET method.

    Args:
        query: Search query
        page: Page number
        limit: Results per page
        store_id: Store ID
        min_price: Minimum price
        max_price: Maximum price
        db: Database session

    Returns:
        Search results
    """
    try:
        # Validate database session
        if db is None:
            logger.error("❌ [SEARCH] Database session is None in search_products_get")
            raise HTTPException(
                status_code=500, detail="Database session not available"
            )

        # Log database session info for debugging
        logger.debug(f"🔍 [SEARCH] Database session type: {type(db)}, id: {id(db)}")

        # Get AI search service
        search_orchestrator = await get_search_orchestrator()
        if not search_orchestrator:
            logger.error("❌ [SEARCH] AI search service not available")
            raise HTTPException(
                status_code=500, detail="AI search service not available"
            )

        # Perform AI search
        results = await search_orchestrator.search_products(
            db=db,
            query=query,
            page=page,
            limit=limit,
            min_price=min_price,
            max_price=max_price,
            similarity_threshold=similarity_threshold,
            store_id=store_id,
        )

        return results

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ [SEARCH] GET search failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search/fallback")
async def search_with_fallback(
    query: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    limit: int = Query(25, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """
    Search products with fallback.

    Args:
        query: Search query
        page: Page number
        limit: Results per page
        db: Database session

    Returns:
        Search results with fallback
    """
    try:
        request = SearchRequest(query=query, page=page, limit=limit)

        # Always use fallback search
        results = await _perform_fuzzy_search(db, request)
        return results

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Fallback search failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/facets")
async def get_product_facets(
    query: Optional[str] = Query(None),
    product_ids: Optional[str] = Query(None),  # Comma-separated
    db: Session = Depends(get_db),
):
    """
    Get product facets.

    Args:
        query: Optional search query
        product_ids: Comma-separated product IDs
        db: Database session

    Returns:
        Product facets
    """
    try:
        facets_service = get_facets_service()
        if not facets_service:
            return {"facets": [], "message": "Facets service not available"}

        # This would be implemented with actual facets logic
        return {
            "facets": [],
            "query": query,
            "product_ids": product_ids.split(",") if product_ids else [],
        }

    except Exception as e:
        logger.error(f"Error getting facets: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search/image")
async def search_products_by_image(
    image_url: str = Query(..., description="URL of the image to search for"),
    page: int = Query(1, ge=1),
    limit: int = Query(25, ge=1, le=100),
    store_id: Optional[str] = Query(
        None, description="Store identifier for multi-store support"
    ),
    min_price: Optional[float] = Query(None),
    max_price: Optional[float] = Query(None),
    similarity_threshold: float = Query(0.7, ge=0.0, le=1.0),
    db: Session = Depends(get_db),
    user_agent: Optional[str] = Query(None),
    ip_address: Optional[str] = Query(None),
):
    """
    Search products by image.

    Args:
        image_url: Image URL
        page: Page number
        limit: Results per page
        store_id: Store ID
        min_price: Minimum price
        max_price: Maximum price
        similarity_threshold: Similarity threshold
        db: Database session
        user_agent: User agent
        ip_address: IP address

    Returns:
        Image search results
    """
    try:
        search_orchestrator = get_search_orchestrator()
        if not search_orchestrator:
            raise HTTPException(
                status_code=500, detail="AI search service not available"
            )

        results = await search_orchestrator.search_products_by_image(
            db=db,
            image_url=image_url,
            page=page,
            limit=limit,
            min_price=min_price,
            max_price=max_price,
            user_agent=user_agent,
            ip_address=ip_address,
            similarity_threshold=similarity_threshold,
            store_id=store_id,
        )

        return results

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in image-based search: {e}")
        raise HTTPException(status_code=500, detail=str(e))
