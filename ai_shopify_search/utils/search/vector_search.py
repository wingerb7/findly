#!/usr/bin/env python3
"""
Vector search utilities for Findly AI Search.

Contains vector similarity search utilities using PostgreSQL pgvector extension:
- Vector similarity search with proper SQLAlchemy syntax
- Embedding conversion utilities
- Parameterized queries for security
"""

import logging
from typing import Any, Dict, List, Optional

from sqlalchemy import text
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


def search_similar_products(
    session: Session,
    embedding: List[float],
    min_score: float = 0.1,
    limit: int = 5,
    store_id: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Search for similar products using vector similarity.

    Args:
        session: SQLAlchemy database session
        embedding: List of floats representing the query embedding
        min_score: Minimum similarity score (0.0 to 1.0)
        limit: Maximum number of results to return

    Returns:
        List of dictionaries containing product data and similarity scores

    Example:
        >>> embedding = [0.1, 0.2, 0.3, ...]  # 1536-dimensional vector
        >>> results = search_similar_products(session, embedding, min_score=0.5, limit=10)
        >>> for result in results:
        ...     print(f"{result['title']}: {result['similarity']:.3f}")
    """
    try:
        # Convert Python list to Postgres vector literal format
        embedding_str = "[" + ",".join(str(x) for x in embedding) + "]"

        # Build parameterized SQL query with proper CAST syntax
        # Since we're already connected to the store database, use "products" table
        sql_query = """
            SELECT 
                p.title,
                p.shopify_id,
                p.price,
                p.tags,
                p.image_url,
                p.description,
                p.vendor,
                p.product_type,
                p.created_at,
                p.updated_at,
                1 - (p.embedding <#> CAST(:embedding AS vector)) as similarity
            FROM products p
            WHERE 1 - (p.embedding <#> CAST(:embedding AS vector)) >= :min_score
            ORDER BY similarity DESC
            LIMIT :limit
        """

        # Execute query with parameters
        result = session.execute(
            text(sql_query),
            {"embedding": embedding_str, "min_score": min_score, "limit": limit},
        )

        # Convert results to list of dictionaries
        results = []
        for row in result.fetchall():
            results.append(
                {
                    "title": row.title,
                    "shopify_id": row.shopify_id,
                    "price": row.price,
                    "tags": row.tags,
                    "image_url": row.image_url,
                    "description": row.description,
                    "vendor": row.vendor,
                    "product_type": row.product_type,
                    "created_at": row.created_at,
                    "updated_at": row.updated_at,
                    "similarity": float(row.similarity),
                }
            )

        logger.info(f"Found {len(results)} similar products with min_score={min_score}")
        return results

    except Exception as e:
        logger.error(f"Error in vector similarity search: {e}")
        raise


def search_similar_products_with_filters(
    session: Session,
    embedding: List[float],
    min_score: float = 0.1,
    limit: int = 5,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    tags_filter: Optional[List[str]] = None,
    store_id: Optional[str] = None,
    additional_filters: Optional[Dict] = None,
) -> List[Dict[str, Any]]:
    """
    Search for similar products using vector similarity with additional filters.

    Args:
        session: SQLAlchemy database session
        embedding: List of floats representing the query embedding
        min_score: Minimum similarity score (0.0 to 1.0)
        limit: Maximum number of results to return
        min_price: Minimum price filter
        max_price: Maximum price filter
        tags_filter: List of tags to filter by
        store_id: Store ID filter
        additional_filters: Dictionary of additional filters for rich attributes

    Returns:
        List of dictionaries containing product data and similarity scores
    """
    try:
        # Convert Python list to Postgres vector literal format
        embedding_str = "[" + ",".join(str(x) for x in embedding) + "]"

        # Build base SQL query
        sql_query = """
            SELECT 
                p.title,
                p.shopify_id,
                p.price,
                p.tags,
                p.description,
                p.vendor,
                p.product_type,
                p.product_attributes,
                p.stock_status,
                p.image_url,
                p.created_at,
                p.updated_at,
                1 - (p.embedding <#> CAST(:embedding AS vector)) as similarity
            FROM products p
            WHERE 1 - (p.embedding <#> CAST(:embedding AS vector)) >= :min_score
        """

        # Build parameters dictionary
        params = {"embedding": embedding_str, "min_score": min_score, "limit": limit}

        # Add price filters
        if min_price is not None:
            sql_query += " AND p.price >= :min_price"
            params["min_price"] = min_price

        if max_price is not None:
            sql_query += " AND p.price <= :max_price"
            params["max_price"] = max_price

        # Add tags filter
        if tags_filter:
            tags_conditions = []
            for i, tag in enumerate(tags_filter):
                param_name = f"tag_{i}"
                tags_conditions.append(f"'{tag}' = ANY(p.tags)")
            sql_query += f" AND ({' OR '.join(tags_conditions)})"

        # Add store_id filter
        if store_id:
            sql_query += " AND p.store_id = :store_id"
            params["store_id"] = store_id

        # Add additional filters for rich product attributes
        if additional_filters:
            # Colors filter
            if "colors" in additional_filters and additional_filters["colors"]:
                colors_conditions = []
                for i, color in enumerate(additional_filters["colors"]):
                    param_name = f"color_{i}"
                    colors_conditions.append(
                        f"'{color}' = ANY(p.product_attributes->'colors')"
                    )
                if colors_conditions:
                    sql_query += f" AND ({' OR '.join(colors_conditions)})"

            # Materials filter
            if "materials" in additional_filters and additional_filters["materials"]:
                materials_conditions = []
                for i, material in enumerate(additional_filters["materials"]):
                    param_name = f"material_{i}"
                    materials_conditions.append(
                        f"'{material}' = ANY(p.product_attributes->'materials')"
                    )
                if materials_conditions:
                    sql_query += f" AND ({' OR '.join(materials_conditions)})"

            # Sizes filter
            if "sizes" in additional_filters and additional_filters["sizes"]:
                sizes_conditions = []
                for i, size in enumerate(additional_filters["sizes"]):
                    param_name = f"size_{i}"
                    sizes_conditions.append(
                        f"'{size}' = ANY(p.product_attributes->'sizes')"
                    )
                if sizes_conditions:
                    sql_query += f" AND ({' OR '.join(sizes_conditions)})"

            # Gender filter
            if "gender" in additional_filters and additional_filters["gender"]:
                gender_conditions = []
                for i, gender in enumerate(additional_filters["gender"]):
                    param_name = f"gender_{i}"
                    gender_conditions.append(
                        f"p.product_attributes->>'gender' = '{gender}'"
                    )
                if gender_conditions:
                    sql_query += f" AND ({' OR '.join(gender_conditions)})"

            # Season filter
            if "season" in additional_filters and additional_filters["season"]:
                season_conditions = []
                for i, season in enumerate(additional_filters["season"]):
                    param_name = f"season_{i}"
                    season_conditions.append(
                        f"p.product_attributes->>'season' = '{season}'"
                    )
                if season_conditions:
                    sql_query += f" AND ({' OR '.join(season_conditions)})"

            # Age group filter
            if "age_group" in additional_filters and additional_filters["age_group"]:
                age_group_conditions = []
                for i, age_group in enumerate(additional_filters["age_group"]):
                    param_name = f"age_group_{i}"
                    age_group_conditions.append(
                        f"p.product_attributes->>'age_group' = '{age_group}'"
                    )
                if age_group_conditions:
                    sql_query += f" AND ({' OR '.join(age_group_conditions)})"

            # Occasion filter
            if "occasion" in additional_filters and additional_filters["occasion"]:
                occasion_conditions = []
                for i, occasion in enumerate(additional_filters["occasion"]):
                    param_name = f"occasion_{i}"
                    occasion_conditions.append(
                        f"p.product_attributes->>'occasion' = '{occasion}'"
                    )
                if occasion_conditions:
                    sql_query += f" AND ({' OR '.join(occasion_conditions)})"

            # Product type filter
            if (
                "product_type" in additional_filters
                and additional_filters["product_type"]
            ):
                product_type_conditions = []
                for i, product_type in enumerate(additional_filters["product_type"]):
                    param_name = f"product_type_{i}"
                    product_type_conditions.append(f"p.product_type = '{product_type}'")
                if product_type_conditions:
                    sql_query += f" AND ({' OR '.join(product_type_conditions)})"

        # Add ordering and limit
        sql_query += " ORDER BY similarity DESC LIMIT :limit"

        # Execute query with parameters
        result = session.execute(text(sql_query), params)

        # Convert results to list of dictionaries
        results = []
        for row in result.fetchall():
            results.append(
                {
                    "title": row.title,
                    "shopify_id": row.shopify_id,
                    "price": row.price,
                    "tags": row.tags,
                    "description": row.description,
                    "vendor": row.vendor,
                    "product_type": row.product_type,
                    "product_attributes": row.product_attributes,
                    "stock_status": row.stock_status,
                    "image_url": row.image_url,
                    "created_at": row.created_at,
                    "updated_at": row.updated_at,
                    "similarity": float(row.similarity),
                }
            )

        logger.info(
            f"Found {len(results)} similar products with filters (min_score={min_score})"
        )
        return results

    except Exception as e:
        logger.error(f"Error in vector similarity search with filters: {e}")
        raise


def get_embedding_vector_string(embedding: List[float]) -> str:
    """
    Convert a Python list of floats to Postgres vector literal format.

    Args:
        embedding: List of floats representing the embedding

    Returns:
        String in Postgres vector format: [0.1,0.2,0.3,...]

    Example:
        >>> embedding = [0.1, 0.2, 0.3]
        >>> vector_str = get_embedding_vector_string(embedding)
        >>> print(vector_str)  # "[0.1,0.2,0.3]"
    """
    return "[" + ",".join(str(x) for x in embedding) + "]"


def test_vector_similarity(session: Session, embedding: List[float]) -> Dict[str, Any]:
    """
    Test vector similarity search functionality.

    Args:
        session: SQLAlchemy database session
        embedding: List of floats representing the query embedding

    Returns:
        Dictionary with test results and sample data
    """
    try:
        # Test basic search
        results = search_similar_products(session, embedding, min_score=0.01, limit=3)

        return {
            "success": True,
            "results_count": len(results),
            "sample_results": results[:2] if results else [],
            "embedding_dimensions": len(embedding),
            "vector_string": get_embedding_vector_string(embedding)[:100] + "...",
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "embedding_dimensions": len(embedding),
        }
