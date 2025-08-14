#!/usr/bin/env python3
"""
Embedding Utils - Embedding generation and management.
Handles embedding generation, retry logic, and model management.
"""

import asyncio
import logging
from typing import List, Optional

from ai_shopify_search.core.embeddings import generate_embedding, get_embedding_model
from ai_shopify_search.core.models import Product
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class EmbeddingUtils:
    """Handles embedding generation and management."""

    def __init__(self, max_retries: int = 3, retry_delay: float = 1.0):
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.logger = logger

    async def generate_embedding_with_retry(self, query: str) -> List[float]:
        """Generate embedding with retry logic for reliability."""
        for attempt in range(self.max_retries):
            try:
                logger.debug(
                    f"🎯 [EMBEDDING] Generating embedding for query: '{query}' (attempt {attempt + 1}/{self.max_retries})"
                )
                embedding_result = generate_embedding(title=query, use_case="query")

                # Extract text_embedding from the result dictionary
                if embedding_result and isinstance(embedding_result, dict):
                    embedding = embedding_result.get("text_embedding")
                else:
                    embedding = embedding_result

                if embedding and len(embedding) > 0:
                    logger.info(
                        f"✅ [EMBEDDING] Successfully generated embedding for query: '{query}' (dimensions: {len(embedding)})"
                    )
                    return embedding
                else:
                    logger.warning(
                        f"⚠️ [EMBEDDING] Generated empty embedding for query: '{query}' (attempt {attempt + 1})"
                    )

            except Exception as e:
                if attempt == self.max_retries - 1:
                    logger.error(
                        f"❌ [EMBEDDING] Failed to generate embedding after {self.max_retries} attempts for query: '{query}': {e}"
                    )
                    raise
                logger.warning(
                    f"⚠️ [EMBEDDING] Embedding generation attempt {attempt + 1} failed for query: '{query}': {e}"
                )
                await asyncio.sleep(self.retry_delay * (attempt + 1))

        # This should never be reached, but just in case
        raise Exception(
            f"Failed to generate embedding for query: '{query}' after {self.max_retries} attempts"
        )

    def get_current_model(self) -> str:
        """Get the current embedding model being used."""
        try:
            model = get_embedding_model("query")
            logger.debug(f"🎯 [EMBEDDING] Current model: {model}")
            return model
        except Exception as e:
            logger.warning(f"⚠️ [EMBEDDING] Failed to get current model: {e}")
            return "unknown"

    def ensure_product_embedding(self, db: Session, product: Product, force: bool = False) -> bool:
        """Ensure a product has a 1536-dim combined/text embedding; update if missing or forced.

        Returns True if updated, False otherwise.
        """
        try:
            # Detect presence/compatibility of vector
            vector = getattr(product, "combined_embedding_vector", None)
            needs_update = force or (vector is None) or (isinstance(vector, list) and len(vector) != 1536)

            if not needs_update:
                return False

            emb = generate_embedding(
                title=product.title,
                description=product.description,
                vendor=product.vendor,
                product_type=product.product_type,
                seo_title=product.seo_title,
                seo_description=product.seo_description,
                product_attributes=product.product_attributes,
                stock_status=product.stock_status,
                sku=product.sku,
                barcode=product.barcode,
                status=product.status,
                tags=product.tags,
                price=product.price,
                category=None,
                subcategory=None,
                doelgroep=None,
                stijl=None,
                gebruik=None,
                seizoen=None,
                merk=None,
                extra=None,
                use_case="product",
                image_url=product.image_url,
                store_id=product.store_id,
            )
            product.combined_embedding_vector = emb
            # Persist minimal JSON mirrors for compatibility (optional)
            product.text_embedding = None
            product.combined_embedding = None
            db.add(product)
            db.commit()
            return True
        except Exception as e:
            logger.error(f"Failed ensure_product_embedding for id={getattr(product,'id',None)}: {e}")
            db.rollback()
            return False

    async def generate_embeddings_batch(
        self, queries: List[str], max_concurrent: int = 5
    ) -> List[Optional[List[float]]]:
        """Generate embeddings for multiple queries with concurrency control."""
        if not queries:
            return []

        logger.info(
            f"🎯 [EMBEDDING] Generating embeddings for {len(queries)} queries (max concurrent: {max_concurrent})"
        )

        # Use semaphore to limit concurrent requests
        semaphore = asyncio.Semaphore(max_concurrent)

        async def generate_single_embedding(query: str) -> Optional[List[float]]:
            async with semaphore:
                try:
                    return await self.generate_embedding_with_retry(query)
                except Exception as e:
                    logger.error(
                        f"❌ [EMBEDDING] Failed to generate embedding for query: '{query}': {e}"
                    )
                    return None

        # Create tasks for all queries
        tasks = [generate_single_embedding(query) for query in queries]

        # Execute all tasks concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Process results
        embeddings = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"❌ [EMBEDDING] Exception for query {i}: {result}")
                embeddings.append(None)
            else:
                embeddings.append(result)

        successful_count = sum(1 for emb in embeddings if emb is not None)
        logger.info(
            f"✅ [EMBEDDING] Generated {successful_count}/{len(queries)} embeddings successfully"
        )

        return embeddings

    def validate_embedding(self, embedding: List[float]) -> bool:
        """Validate that an embedding is properly formatted."""
        if not embedding:
            return False

        if not isinstance(embedding, list):
            return False

        if len(embedding) == 0:
            return False

        # Check if all elements are numeric
        try:
            for value in embedding:
                if not isinstance(value, (int, float)):
                    return False
        except Exception:
            return False

        return True

    def normalize_embedding(self, embedding: List[float]) -> List[float]:
        """Normalize embedding vector to unit length."""
        if not self.validate_embedding(embedding):
            raise ValueError("Invalid embedding provided for normalization")

        # Calculate magnitude
        magnitude = sum(x * x for x in embedding) ** 0.5

        if magnitude == 0:
            raise ValueError("Cannot normalize zero vector")

        # Normalize
        normalized = [x / magnitude for x in embedding]
        return normalized

    def calculate_similarity(
        self, embedding1: List[float], embedding2: List[float]
    ) -> float:
        """Calculate cosine similarity between two embeddings."""
        if not self.validate_embedding(embedding1) or not self.validate_embedding(
            embedding2
        ):
            raise ValueError("Invalid embeddings provided for similarity calculation")

        if len(embedding1) != len(embedding2):
            raise ValueError("Embeddings must have the same dimensions")

        # Calculate dot product
        dot_product = sum(a * b for a, b in zip(embedding1, embedding2))

        # Calculate magnitudes
        magnitude1 = sum(x * x for x in embedding1) ** 0.5
        magnitude2 = sum(x * x for x in embedding2) ** 0.5

        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0

        # Calculate cosine similarity
        similarity = dot_product / (magnitude1 * magnitude2)

        # Clamp to [-1, 1] range
        similarity = max(-1.0, min(1.0, similarity))

        return similarity

    def get_embedding_dimensions(self, embedding: List[float]) -> int:
        """Get the number of dimensions in an embedding."""
        if not self.validate_embedding(embedding):
            return 0
        return len(embedding)

    def is_embedding_compatible(
        self, embedding1: List[float], embedding2: List[float]
    ) -> bool:
        """Check if two embeddings are compatible (same dimensions)."""
        if not self.validate_embedding(embedding1) or not self.validate_embedding(
            embedding2
        ):
            return False

        return len(embedding1) == len(embedding2)
