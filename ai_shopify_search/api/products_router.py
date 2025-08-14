#!/usr/bin/env python3
"""
Products Router - Backward Compatibility Layer

This module provides backward compatibility for the old products_router interface.
It now uses the new modular structure under the hood and removes debug functions.
"""

import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ai_shopify_search.api.schemas import SearchResponse
from ai_shopify_search.core.database import get_db

from .products.products_import_router import router as import_router
from .products.products_schemas import (
    ImportProgressResponse,
    ProductImportResponse,
    SearchRequest,
)
from .products.products_search_router import router as search_router
from .products.products_utility_router import router as utility_router

logger = logging.getLogger(__name__)
router = APIRouter()

# Include all routes from the new modular structure
router.include_router(import_router, prefix="", tags=["products-import"])
router.include_router(search_router, prefix="", tags=["products-search"])
router.include_router(utility_router, prefix="", tags=["products-utility"])


# Backward compatibility endpoints
@router.get("/import/test-connection")
async def test_shopify_connection(
    shopify_store_url: Optional[str] = Query(
        None, description="Optional: Override store URL from .env file"
    ),
    access_token: Optional[str] = Query(
        None, description="Optional: Override access token from .env file"
    ),
):
    """
    Test Shopify connection.

    Args:
        shopify_store_url: Optional Shopify store URL
        access_token: Optional access token

    Returns:
        Connection test results
    """
    return await import_router.test_shopify_connection(shopify_store_url, access_token)


@router.get("/import/count-products")
async def count_shopify_products(
    shopify_store_url: Optional[str] = Query(
        None, description="Optional: Override store URL from .env file"
    ),
    access_token: Optional[str] = Query(
        None, description="Optional: Override access token from .env file"
    ),
):
    """
    Count Shopify products.

    Args:
        shopify_store_url: Optional Shopify store URL
        access_token: Optional access token

    Returns:
        Product count results
    """
    return await import_router.count_shopify_products(shopify_store_url, access_token)


@router.post("/import/shopify", response_model=ProductImportResponse)
async def import_shopify_products(
    shopify_store_url: Optional[str] = Query(
        None, description="Optional: Override store URL from .env file"
    ),
    access_token: Optional[str] = Query(
        None, description="Optional: Override access token from .env file"
    ),
    generate_embeddings: bool = Query(
        True, description="Generate AI embeddings for search"
    ),
    generate_image_embeddings: bool = Query(
        False, description="Generate image embeddings with OpenCLIP"
    ),
    store_id: Optional[str] = Query(
        None, description="Optional: Store identifier for multi-store support"
    ),
    limit: Optional[int] = Query(
        None, description="Optional: Limit number of products to import (default: all)"
    ),
    db: Session = Depends(get_db),
):
    """
    Import Shopify products.

    Args:
        shopify_store_url: Optional Shopify store URL
        access_token: Optional access token
        generate_embeddings: Whether to generate embeddings
        generate_image_embeddings: Whether to generate image embeddings
        store_id: Store ID
        limit: Product limit
        db: Database session

    Returns:
        Import response
    """
    return await import_router.import_shopify_products(
        shopify_store_url,
        access_token,
        generate_embeddings,
        generate_image_embeddings,
        store_id,
        limit,
        db,
    )


@router.get("/import/status")
async def get_import_status():
    """
    Get import status.

    Returns:
        Import status information
    """
    return await import_router.get_import_status()


@router.get("/import/progress/{import_id}", response_model=ImportProgressResponse)
async def get_import_progress(import_id: str):
    """
    Get import progress.

    Args:
        import_id: Import ID

    Returns:
        Import progress response
    """
    return await import_router.get_import_progress(import_id)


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
    return await search_router.search_products(request, db, user_agent, ip_address)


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

    Returns:
        Search results
    """
    return await search_router.search_products_get(
        query, page, limit, store_id, min_price, max_price
    )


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
    return await search_router.search_with_fallback(query, page, limit, db)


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
    return await search_router.get_product_facets(query, product_ids, db)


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
    return await search_router.search_products_by_image(
        image_url,
        page,
        limit,
        store_id,
        min_price,
        max_price,
        similarity_threshold,
        db,
        user_agent,
        ip_address,
    )


@router.get("/products/{shopify_id}/details")
async def get_product_details(
    shopify_id: str,
    shopify_store_url: Optional[str] = Query(
        None, description="Optional: Override store URL from .env file"
    ),
    access_token: Optional[str] = Query(
        None, description="Optional: Override access token from .env file"
    ),
):
    """
    Get product details by Shopify ID.

    Args:
        shopify_id: Shopify product ID
        shopify_store_url: Optional Shopify store URL
        access_token: Optional access token

    Returns:
        Product details
    """
    return await utility_router.get_product_details(
        shopify_id, shopify_store_url, access_token
    )
