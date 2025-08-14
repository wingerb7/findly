#!/usr/bin/env python3
"""
Fallback Logic - Contains fallback search mechanisms and GPT calls.
Handles text-based search fallbacks when vector search fails.
"""

import logging
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy.orm import Session

from ai_shopify_search.core.models import Product
from ai_shopify_search.utils.search.fuzzy_search import fuzzy_search_products

logger = logging.getLogger(__name__)


class FallbackLogic:
    """Handles fallback search mechanisms when primary search fails."""

    def __init__(self):
        self.logger = logger

    async def fallback_text_search(
        self,
        db: Session,
        query: str,
        page: int,
        limit: int,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """Fallback to text-based search when AI search fails."""
        logger.info(
            f"🔄 [FUZZY SEARCH START] Query: '{query}', page: {page}, limit: {limit}"
        )

        try:
            logger.info(f"🔍 [FUZZY SEARCH] Using fuzzy search for query: '{query}'")

            result = await fuzzy_search_products(
                session=db, query=query, limit=limit, page=page
            )

            logger.info(
                f"✅ [FUZZY SEARCH] Found {len(result.get('results', []))} results"
            )

            # Add fallback indicator
            result["fallback_used"] = True
            result["search_type"] = "fuzzy_fallback"

            logger.info(
                f"✅ [FUZZY SEARCH COMPLETE] Query: '{query}', Results: {len(result.get('results', []))}"
            )
            return result

        except Exception as e:
            logger.error(f"❌ [FUZZY SEARCH ERROR] Query: '{query}', Error: {e}")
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
                "search_type": "fuzzy_error",
                "query": query,
                "fallback_used": True,
                "error": str(e),
            }

    async def fallback_text_search_simple(
        self,
        db: Session,
        query: str,
        page: int,
        limit: int,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        store_id: Optional[str] = None,
    ) -> Tuple[List[Dict[str, Any]], int]:
        """Simple text-based search fallback when vector search fails."""
        # DEFENSIVE CHECK: Validate database session
        if db is None:
            logger.error(
                "❌ [FALLBACK] Database session is None in fallback_text_search_simple"
            )
            return [], 0

        # Log database session info for debugging
        logger.debug(
            f"🔍 [FALLBACK] Database session type: {type(db)}, id: {id(db)} in fallback_text_search_simple"
        )

        try:
            logger.info(f"🔍 [TEXT SEARCH] Performing text search for query: '{query}'")

            # DEBUG: Log database connection info
            try:
                db_url = (
                    str(db.bind.url)
                    if hasattr(db, "bind") and hasattr(db.bind, "url")
                    else "Unknown"
                )
                logger.info(f"🔍 [TEXT SEARCH] Connected to database: {db_url}")

                # Check if we can access the database schema
                from sqlalchemy import inspect

                inspector = inspect(db.bind)
                tables = inspector.get_table_names()
                logger.info(f"🔍 [TEXT SEARCH] Available tables: {tables}")

                # Check products table columns
                if "products" in tables:
                    columns = inspector.get_columns("products")
                    column_names = [col["name"] for col in columns]
                    logger.info(
                        f"🔍 [TEXT SEARCH] Products table columns: {column_names}"
                    )

                    # Check specifically for image_url
                    if "image_url" in column_names:
                        logger.info(
                            f"✅ [TEXT SEARCH] image_url column found in database"
                        )
                    else:
                        logger.warning(
                            f"⚠️ [TEXT SEARCH] image_url column NOT found in database"
                        )
                else:
                    logger.warning(
                        f"⚠️ [TEXT SEARCH] Products table not found in database"
                    )

            except Exception as e:
                logger.warning(
                    f"⚠️ [TEXT SEARCH] Could not inspect database schema: {e}"
                )

            # DEFENSIVE CHECK: Ensure database session is still valid
            if not hasattr(db, "query"):
                logger.error(
                    "❌ [FALLBACK] Database session has no 'query' attribute in fallback_text_search_simple"
                )
                return [], 0

            # Build base query - DEFENSIVE: Only select columns that exist
            try:
                # Try to use the full Product model first
                base_query = db.query(Product)
            except Exception as e:
                logger.warning(
                    f"⚠️ [TEXT SEARCH] Full Product model failed, using basic query: {e}"
                )
                # Rollback the transaction to clean state
                try:
                    db.rollback()
                except:
                    pass

                # Fallback: Use basic columns that we know exist
                from sqlalchemy import text

                base_query = db.query(
                    Product.id,
                    Product.shopify_id,
                    Product.title,
                    Product.description,
                    Product.price,
                    Product.vendor,
                    Product.product_type,
                    Product.tags,
                )

            # Add store filter if provided
            if store_id:
                base_query = base_query.filter(Product.store_id == store_id)

            # Add text search conditions
            search_conditions = []
            search_terms = query.lower().split()

            for term in search_terms:
                if len(term) >= 2:  # Only search for terms with 2+ characters
                    search_conditions.append(
                        db.or_(
                            Product.title.ilike(f"%{term}%"),
                            (
                                Product.description.ilike(f"%{term}%")
                                if Product.description
                                else False
                            ),
                            (
                                Product.vendor.ilike(f"%{term}%")
                                if Product.vendor
                                else False
                            ),
                            (
                                Product.product_type.ilike(f"%{term}%")
                                if Product.product_type
                                else False
                            ),
                        )
                    )

            if search_conditions:
                base_query = base_query.filter(db.or_(*search_conditions))

            # Add price filters
            if min_price is not None:
                base_query = base_query.filter(Product.price >= min_price)
            if max_price is not None:
                base_query = base_query.filter(Product.price <= max_price)

            # Get total count
            total_count = base_query.count()

            # Apply pagination and ordering
            results = (
                base_query.order_by(Product.id.desc())
                .offset((page - 1) * limit)
                .limit(limit)
                .all()
            )

            # Convert to dictionary format - DEFENSIVE: Handle missing columns
            formatted_results = []
            for product in results:
                # Check if product has image_url attribute
                image_url = None
                try:
                    if hasattr(product, "image_url"):
                        image_url = product.image_url
                except Exception:
                    logger.debug(
                        f"⚠️ [TEXT SEARCH] image_url not available for product {getattr(product, 'id', 'unknown')}"
                    )

                formatted_results.append(
                    {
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
                            getattr(product, "tags", [])
                            if getattr(product, "tags", None)
                            else []
                        ),
                        "similarity": 0.5,  # Default similarity for text search
                        "search_type": "text_fallback",
                    }
                )

            logger.info(f"✅ [TEXT SEARCH] Found {len(formatted_results)} results")
            return formatted_results, total_count

        except Exception as e:
            logger.error(f"❌ [TEXT SEARCH] Error in text search: {e}")
            return [], 0

    async def gpt_fallback_search(
        self, query: str, context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """GPT-powered fallback search when all other methods fail."""
        logger.info(f"🤖 [GPT FALLBACK] Using GPT fallback for query: '{query}'")

        try:
            # TODO: Implement GPT fallback logic
            # This would involve calling OpenAI's API to generate search suggestions
            # or to rephrase the query for better results

            logger.warning(f"⚠️ [GPT FALLBACK] GPT fallback not yet implemented")
            return {
                "results": [],
                "search_type": "gpt_fallback",
                "query": query,
                "fallback_used": True,
                "error": "GPT fallback not yet implemented",
            }

        except Exception as e:
            logger.error(f"❌ [GPT FALLBACK] Error in GPT fallback: {e}")
            return {
                "results": [],
                "search_type": "gpt_error",
                "query": query,
                "fallback_used": True,
                "error": str(e),
            }
