#!/usr/bin/env python3
"""
Vector Search Utils - Low-level cosine similarity queries and direct database interaction.
Handles vector search operations using pgvector and combined_embedding_vector.
"""

import json
import logging
from typing import Any, Dict, List, Optional, Tuple, Union

from sqlalchemy import text
from sqlalchemy.orm import Session

from ai_shopify_search.core.models import Product

# ✅ Correcte import voor pgvector
try:
    from pgvector.sqlalchemy import Vector

    VECTOR_AVAILABLE = True
except ImportError:
    Vector = None
    VECTOR_AVAILABLE = False

logger = logging.getLogger(__name__)


class VectorSearchUtils:
    """Utility class for vector-based search operations."""

    def __init__(self):
        self.similarity_threshold = 0.7

    def build_search_query(
        self,
        db: Session,
        embedding_str: Union[str, List[float]],
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        page: int = 1,
        limit: int = 25,
        similarity_threshold: float = 0.7,
        store_id: Optional[str] = None,
    ) -> Tuple[List[Dict[str, Any]], int]:
        """
        Build and execute search query using combined_embedding_vector for AI search.

        Args:
            db: Database session
            embedding_str: Query embedding as string or list of floats
            min_price: Minimum price filter
            max_price: Maximum price filter
            page: Page number
            limit: Results per page
            similarity_threshold: Minimum similarity score
            store_id: Store identifier

        Returns:
            Tuple of (results, total_count)
        """
        # DEFENSIVE CHECK: Validate database session
        if db is None:
            logger.error(
                "❌ [VECTOR SEARCH] Database session is None in build_search_query"
            )
            raise ValueError("Database session cannot be None")

        # Log database session info for debugging
        logger.debug(
            f"🔍 [VECTOR SEARCH] Database session type: {type(db)}, id: {id(db)}"
        )

        try:
            logger.info(
                f"🔍 [VECTOR SEARCH] Building search query with combined_embedding_vector"
            )

            # Parse embedding string to list
            embedding_list = self._parse_embedding(embedding_str)

            # DEFENSIVE CHECK: Ensure database session is still valid
            if not hasattr(db, "query"):
                logger.error(
                    "❌ [VECTOR SEARCH] Database session has no 'query' attribute"
                )
                raise ValueError("Invalid database session - missing 'query' attribute")

            # Build the base query using combined_embedding_vector - DEFENSIVE: Handle missing columns
            try:
                base_query = db.query(Product).filter(
                    Product.combined_embedding_vector.isnot(None)
                )
            except Exception as e:
                logger.warning(f"⚠️ [VECTOR SEARCH] Full Product model failed: {e}")
                # Rollback the transaction to clean state
                try:
                    db.rollback()
                    logger.debug(f"🔍 [VECTOR SEARCH] Transaction rolled back")
                except Exception as rollback_error:
                    logger.warning(
                        f"⚠️ [VECTOR SEARCH] Rollback failed: {rollback_error}"
                    )

                # Fallback: Use basic query without problematic columns
                try:
                    logger.info(f"🔍 [VECTOR SEARCH] Using fallback SQL query")
                    base_query = db.query(
                        Product.id,
                        Product.shopify_id,
                        Product.title,
                        Product.description,
                        Product.price,
                        Product.vendor,
                        Product.product_type,
                        Product.tags,
                    ).filter(Product.combined_embedding_vector.isnot(None))
                except Exception as fallback_error:
                    logger.error(
                        f"❌ [VECTOR SEARCH] Fallback query also failed: {fallback_error}"
                    )
                    # Try raw SQL as last resort
                    return self._execute_raw_sql_fallback(
                        db, store_id, min_price, max_price
                    )

            # Add store filter if provided
            if store_id:
                base_query = base_query.filter(Product.store_id == store_id)
                logger.info(f"🔍 [VECTOR SEARCH] Filtering by store_id: {store_id}")

            # Add price filters
            if min_price is not None:
                base_query = base_query.filter(Product.price >= min_price)
                logger.info(f"💰 [VECTOR SEARCH] Applied min_price filter: {min_price}")

            if max_price is not None:
                base_query = base_query.filter(Product.price <= max_price)
                logger.info(f"💰 [VECTOR SEARCH] Applied max_price filter: {max_price}")

            # Add similarity search using combined_embedding_vector
            if VECTOR_AVAILABLE and embedding_list and len(embedding_list) == 1536:
                try:
                    # Convert embedding list to proper vector format for pgvector
                    embedding_str = (
                        "[" + ",".join(str(float(x)) for x in embedding_list) + "]"
                    )

                    # Use raw SQL for cosine distance with pgvector.
                    # Our scoring uses L2-like mapping: score = 1 / (1 + distance).
                    # If a similarity_threshold s is provided, convert to a distance threshold: d <= (1/s) - 1
                    cosine_distance_threshold = None
                    if similarity_threshold is not None:
                        try:
                            s = float(similarity_threshold)
                            if s > 0:
                                cosine_distance_threshold = (1.0 / s) - 1.0
                        except Exception:
                            cosine_distance_threshold = None
                    sql_query = f"""
                    WITH hits AS (
                        SELECT
                            (p.combined_embedding_vector <-> '{embedding_str}'::vector) AS distance,
                            1.0 / (1.0 + (p.combined_embedding_vector <-> '{embedding_str}'::vector)) AS score,
                            p.id,
                            p.shopify_id,
                            p.title,
                            p.description,
                            p.price,
                            p.image_url,
                            p.vendor,
                            p.product_type,
                            p.tags,
                            p.product_attributes,
                            p.combined_embedding_vector,
                            p.created_at,
                            p.updated_at
                        FROM products p
                        WHERE p.combined_embedding_vector IS NOT NULL
                        {f"AND (p.combined_embedding_vector <-> '{embedding_str}'::vector) <= {cosine_distance_threshold}" if cosine_distance_threshold is not None else ''}
                    """

                    # Add store filter if provided
                    if store_id:
                        sql_query += f" AND p.store_id = '{store_id}'"

                    # Add price filters if provided
                    if min_price is not None:
                        sql_query += f" AND p.price >= {min_price}"
                    if max_price is not None:
                        sql_query += f" AND p.price <= {max_price}"

                    sql_query += f"""
                        ORDER BY distance ASC
                        LIMIT {limit} OFFSET {(page - 1) * limit}
                    )
                    SELECT * FROM hits
                    ORDER BY score DESC"""

                    logger.info(
                        f"🎯 [VECTOR SEARCH] Using raw SQL for vector similarity search with threshold: {similarity_threshold}"
                    )

                    # Execute raw SQL query using an independent Connection to avoid
                    # session transaction issues (e.g., set_session inside a tx)
                    logger.info(f"🔍 [VECTOR SEARCH] Executing SQL query...")
                    from ai_shopify_search.core.config import VECTOR_PROBES
                    bind = db.get_bind()
                    with bind.connect() as conn:
                        # Reduce query cost by limiting IVFFlat probes
                        try:
                            conn.execute(text(f"SET LOCAL ivfflat.probes = {int(VECTOR_PROBES)}"))
                        except Exception:
                            pass
                        result = conn.execute(text(sql_query))
                        results_with_similarity = result.mappings().all()
                    logger.info(
                        f"🔍 [VECTOR SEARCH] SQL returned {len(results_with_similarity)} mapped results"
                    )

                    # Get total count for pagination
                    count_query = f"""
                    SELECT COUNT(*)
                    FROM products p
                    WHERE p.combined_embedding_vector IS NOT NULL
                    {f"AND (p.combined_embedding_vector <-> '{embedding_str}'::vector) <= {cosine_distance_threshold}" if cosine_distance_threshold is not None else ''}
                    """

                    if store_id:
                        count_query += f" AND p.store_id = '{store_id}'"
                    if min_price is not None:
                        count_query += f" AND p.price >= {min_price}"
                    if max_price is not None:
                        count_query += f" AND p.price <= {max_price}"

                    from ai_shopify_search.core.config import VECTOR_PROBES as _VP
                    bind2 = db.get_bind()
                    with bind2.connect() as conn2:
                        try:
                            conn2.execute(text(f"SET LOCAL ivfflat.probes = {int(_VP)}"))
                        except Exception:
                            pass
                        total_count = conn2.execute(text(count_query)).scalar()

                except Exception as e:
                    logger.error(
                        f"❌ [VECTOR SEARCH] Error in vector similarity search: {e}"
                    )
                    return [], 0
            else:
                # Fallback to text search if no embedding or pgvector
                logger.info(f"🔄 [VECTOR SEARCH] No embedding or pgvector available")
                return [], 0

            # Convert to dictionary format using robust mapping
            logger.info(
                f"🔍 [VECTOR SEARCH] Converting {len(results_with_similarity)} mapped results to dict format"
            )
            results = self._convert_mapped_results_to_dict(results_with_similarity)

            # Log distance and score stats
            if results:
                distances = [
                    r["distance"] for r in results if r["distance"] is not None
                ]
                scores = [r["score"] for r in results if r["score"] is not None]
                logger.info(
                    f"✅ [VECTOR SEARCH] Found {len(results)} results - dist[min={min(distances):.4f}, max={max(distances):.4f}] score[max={max(scores):.4f}]"
                )
            else:
                logger.info("✅ [VECTOR SEARCH] No results found")

            return results, total_count

        except Exception as e:
            logger.error(f"❌ [VECTOR SEARCH] Error in build_search_query: {e}")
            import traceback

            logger.error(f"❌ [VECTOR SEARCH] Full traceback: {traceback.format_exc()}")
            return [], 0

    def _parse_embedding(self, embedding_str: Union[str, List[float]]) -> List[float]:
        """Parse embedding string to list of floats."""
        embedding_list = []
        if isinstance(embedding_str, str):
            # Handle string representation of list
            if embedding_str.startswith("[") and embedding_str.endswith("]"):
                # Remove brackets and split by comma
                embedding_str_clean = embedding_str[1:-1]
                try:
                    embedding_list = [
                        float(x.strip())
                        for x in embedding_str_clean.split(",")
                        if x.strip()
                    ]
                except (ValueError, AttributeError) as e:
                    logger.warning(
                        f"⚠️ [VECTOR SEARCH] Failed to parse embedding string as list: {e}"
                    )
                    embedding_list = []
            else:
                # Try JSON parsing
                try:
                    parsed = json.loads(embedding_str.replace("'", '"'))
                    if isinstance(parsed, list):
                        embedding_list = parsed
                    else:
                        logger.warning(
                            f"⚠️ [VECTOR SEARCH] Invalid embedding format, using empty list"
                        )
                        embedding_list = []
                except (json.JSONDecodeError, ValueError) as e:
                    logger.warning(
                        f"⚠️ [VECTOR SEARCH] Failed to parse embedding string: {e}, using empty list"
                    )
                    embedding_list = []
        elif isinstance(embedding_str, list):
            embedding_list = embedding_str
        else:
            logger.warning(
                f"⚠️ [VECTOR SEARCH] Unknown embedding format: {type(embedding_str)}, using empty list"
            )
            embedding_list = []

        return embedding_list

    def _convert_results_to_dict(
        self, results_with_similarity: List
    ) -> List[Dict[str, Any]]:
        """DEPRECATED: Use _convert_mapped_results_to_dict instead."""
        results = []
        for result in results_with_similarity:
            if hasattr(result, "similarity"):
                # If similarity was calculated (ORM result)
                product = result[0]  # First element is the Product object
                similarity = result[1]  # Second element is the similarity score
            elif hasattr(result, "_fields") or isinstance(result, tuple):
                # Raw SQL result (Row object or tuple)
                if isinstance(result, tuple):
                    # Handle tuple result from raw SQL
                    product_data = result
                    logger.info(f"🔍 [VECTOR SEARCH] Tuple length: {len(product_data)}")
                    logger.info(
                        f"🔍 [VECTOR SEARCH] Tuple elements: {[f'{i}: {product_data[i]}' for i in range(min(len(product_data), 3))]}"
                    )
                    logger.info(
                        f"🔍 [VECTOR SEARCH] Last element (similarity): {product_data[-1] if len(product_data) > 0 else 'None'}"
                    )

                    # Extract similarity (should be at index 10, the last element)
                    if len(product_data) >= 11:
                        similarity = product_data[10]  # Explicit index for similarity
                    else:
                        similarity = product_data[-1] if len(product_data) > 0 else 0.5

                    # Create a mock product object with the data
                    class MockProduct:
                        def __init__(self, data):
                            self.id = data[0] if len(data) > 0 else None
                            self.shopify_id = data[1] if len(data) > 1 else None
                            self.title = data[2] if len(data) > 2 else None
                            self.description = data[3] if len(data) > 3 else None
                            self.price = data[4] if len(data) > 4 else None
                            self.image_url = data[5] if len(data) > 5 else None
                            self.vendor = data[6] if len(data) > 6 else None
                            self.product_type = data[7] if len(data) > 7 else None
                            self.tags = data[8] if len(data) > 8 else []
                            self.combined_embedding_vector = (
                                data[9] if len(data) > 9 else None
                            )

                    product = MockProduct(product_data)
                else:
                    # Handle Row object from raw SQL
                    product = result
                    similarity = getattr(result, "similarity", 0.5)
            else:
                # If no similarity was calculated (fallback)
                product = result
                similarity = 0.5  # Default similarity

            # Ensure image_url is always included, even if None - DEFENSIVE: Handle missing columns
            image_url = None
            try:
                if hasattr(product, "image_url"):
                    image_url = product.image_url
            except Exception:
                logger.debug(
                    f"⚠️ [VECTOR SEARCH] image_url not available for product {getattr(product, 'id', 'unknown')}"
                )

            # Debug: Log product attributes
            logger.debug(
                f"🔍 [VECTOR SEARCH] Processing product - ID: {getattr(product, 'id', 'N/A')}, Price: {getattr(product, 'price', 'N/A')}"
            )

            # Safe price conversion with error handling
            price_value = getattr(product, "price", None)
            safe_price = None
            if price_value is not None:
                try:
                    safe_price = float(price_value)
                except (ValueError, TypeError) as e:
                    logger.error(
                        f"❌ [VECTOR SEARCH] Invalid price value: {price_value} (type: {type(price_value)}) for product {getattr(product, 'id', 'unknown')}"
                    )
                    # Log all product attributes for debugging
                    logger.error(
                        f"❌ [VECTOR SEARCH] Product attributes: {[attr for attr in dir(product) if not attr.startswith('_')]}"
                    )
                    safe_price = None

            results.append(
                {
                    "id": getattr(product, "id", None),
                    "shopify_id": getattr(product, "shopify_id", None),
                    "title": getattr(product, "title", ""),
                    "description": getattr(product, "description", None),
                    "price": safe_price,
                    "image_url": image_url,  # Will be None if column doesn't exist
                    "vendor": getattr(product, "vendor", None),
                    "product_type": getattr(product, "product_type", None),
                    "tags": (
                        getattr(product, "tags", [])
                        if getattr(product, "tags", None)
                        else []
                    ),
                    "similarity": self._safe_float_conversion(similarity, "similarity"),
                    "search_type": "ai",
                }
            )

        return results

    def _to_float(self, value: Any) -> Optional[float]:
        """Safely convert a value to float with None fallback."""
        try:
            return float(value) if value is not None else None
        except Exception:
            return None

    def _convert_mapped_results_to_dict(
        self, mapped_results: List[Any]
    ) -> List[Dict[str, Any]]:
        """Convert SQLAlchemy mapped results to dictionary format with robust type handling."""
        results = []

        for row in mapped_results:
            try:
                result = {
                    "id": row["id"],
                    "shopify_id": row["shopify_id"],
                    "title": row["title"],
                    "description": row.get("description"),
                    "price": self._to_float(row["price"]),
                    "score": self._to_float(row["score"]),
                    "distance": self._to_float(row["distance"]),
                    "vendor": row.get("vendor"),
                    "product_type": row.get("product_type"),
                    "tags": row.get("tags", []),
                    "product_attributes": row.get("product_attributes", {}),
                    "image_url": row.get("image_url"),
                    "created_at": row.get("created_at"),
                    "updated_at": row.get("updated_at"),
                    "search_type": "ai",
                }

                # Fallback score calculation if needed
                if result["score"] is None and result["distance"] is not None:
                    result["score"] = 1.0 / (1.0 + result["distance"])

                # Normalize and clamp score
                if result["score"] is not None:
                    result["score"] = max(0.0, min(1.0, result["score"]))

                results.append(result)

            except Exception as e:
                logger.error(f"❌ [VECTOR SEARCH] Error processing result row: {e}")
                continue

        # Sanity checks
        if results:
            try:
                assert all(
                    "score" in x and isinstance(x["score"], (float, int, type(None)))
                    for x in results
                ), "invalid score mapping"
                assert all(
                    "shopify_id" in x and isinstance(x["shopify_id"], str)
                    for x in results
                ), "invalid shopify_id mapping"
            except AssertionError as e:
                logger.error(f"❌ [VECTOR SEARCH] Sanity check failed: {e}")

        return results

    def _execute_raw_sql_fallback(
        self,
        db: Session,
        store_id: Optional[str],
        min_price: Optional[float],
        max_price: Optional[float],
    ) -> Tuple[List[Dict[str, Any]], int]:
        """Execute raw SQL as last resort fallback."""
        try:
            from sqlalchemy import text

            logger.info(f"🔍 [VECTOR SEARCH] Using raw SQL as last resort")
            sql_query = text(
                """
                SELECT id, shopify_id, title, description, price, vendor, product_type, tags
                FROM products 
                WHERE combined_embedding_vector IS NOT NULL
            """
            )
            if store_id:
                sql_query = text(
                    """
                    SELECT id, shopify_id, title, description, price, vendor, product_type, tags
                    FROM products 
                    WHERE combined_embedding_vector IS NOT NULL AND store_id = :store_id
                """
                )
            result = db.execute(sql_query, {"store_id": store_id} if store_id else {})
            rows = result.fetchall()
            # Convert to mock products
            results = []
            for row in rows:

                class MockProduct:
                    def __init__(self, data):
                        self.id = data[0] if len(data) > 0 else None
                        self.shopify_id = data[1] if len(data) > 1 else None
                        self.title = data[2] if len(data) > 2 else None
                        self.description = data[3] if len(data) > 3 else None
                        self.price = data[4] if len(data) > 4 else None
                        self.vendor = data[5] if len(data) > 5 else None
                        self.product_type = data[6] if len(data) > 6 else None
                        self.tags = data[7] if len(data) > 7 else []
                        self.image_url = None  # Not available in fallback

                results.append(MockProduct(row))
            return results, len(results)
        except Exception as raw_sql_error:
            logger.error(f"❌ [VECTOR SEARCH] Raw SQL also failed: {raw_sql_error}")
            return [], 0
