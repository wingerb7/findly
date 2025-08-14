#!/usr/bin/env python3
"""
Shopify Import Orchestrator Module

This module orchestrates all Shopify import operations using the extracted modules.
Main entry point for Shopify import functionality.
"""

import asyncio
import logging
import time
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from ai_shopify_search.core.embeddings import (
    generate_batch_image_embeddings,
    generate_embedding,
)
from ai_shopify_search.utils.embedding_utils import EmbeddingUtils

# Import core modules
from ai_shopify_search.core.models import Product
from ai_shopify_search.core.progress_tracker import progress_tracker

# Import extracted modules
from .shopify_api_client import ShopifyAPIClient, ShopifyAPIConfig
from .shopify_metrics import ShopifyMetrics
from .shopify_product_parser import ParsedProduct, ShopifyProductParser

logger = logging.getLogger(__name__)

# Constants
DEFAULT_BATCH_SIZE = 200
DEFAULT_MAX_RETRIES = 3
DEFAULT_RATE_LIMIT = 2.0


@dataclass
class ImportConfig:
    """Configuration for import operations."""

    batch_size: int = DEFAULT_BATCH_SIZE
    max_retries: int = DEFAULT_MAX_RETRIES
    rate_limit: float = DEFAULT_RATE_LIMIT
    generate_embeddings: bool = True
    generate_image_embeddings: bool = False
    store_id: Optional[str] = None


@dataclass
class ImportResult:
    """Result of an import operation."""

    success: bool
    imported_count: int
    failed_count: int
    errors: List[str]
    message: str
    shop_name: Optional[str]
    response_time: float
    import_id: Optional[str]
    new_or_updated: Dict[str, int]


class ShopifyImportOrchestrator:
    """
    Main orchestrator for Shopify import operations.

    Coordinates all import modules and provides a unified interface.
    """

    def __init__(self, config: Optional[ImportConfig] = None):
        """
        Initialize the Shopify import orchestrator.

        Args:
            config: Configuration for import operations
        """
        self.config = config or ImportConfig()

        # Initialize all modules
        self._initialize_modules()

        logger.info("Initialized ShopifyImportOrchestrator")

    def _initialize_modules(self):
        """Initialize all import modules."""
        try:
            api_config = ShopifyAPIConfig(rate_limit=self.config.rate_limit)
            self.api_client = ShopifyAPIClient(api_config)
            logger.debug("Initialized ShopifyAPIClient")
        except Exception as e:
            logger.warning(f"Failed to initialize ShopifyAPIClient: {e}")
            self.api_client = None

        try:
            self.product_parser = ShopifyProductParser()
            logger.debug("Initialized ShopifyProductParser")
        except Exception as e:
            logger.warning(f"Failed to initialize ShopifyProductParser: {e}")
            self.product_parser = None

        try:
            self.metrics = ShopifyMetrics()
            logger.debug("Initialized ShopifyMetrics")
        except Exception as e:
            logger.warning(f"Failed to initialize ShopifyMetrics: {e}")
            self.metrics = None

    async def test_connection(
        self, store_url: str, access_token: str
    ) -> Dict[str, Any]:
        """
        Test connection to Shopify store.

        Args:
            store_url: Shopify store URL
            access_token: Shopify access token

        Returns:
            Dictionary with connection test results
        """
        if not self.api_client:
            return {
                "success": False,
                "error": "API client not initialized",
                "shop_name": None,
            }

        try:
            async with self.api_client:
                result = await self.api_client.test_connection(store_url, access_token)

                if self.metrics:
                    self.metrics.record_api_request(
                        endpoint="/admin/api/shop.json",
                        success=result["success"],
                        response_time=0.0,  # Would be calculated in actual implementation
                    )

                return result

        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return {"success": False, "error": str(e), "shop_name": None}

    async def get_products(
        self, store_url: str, access_token: str, limit: int = 250
    ) -> List[Dict[str, Any]]:
        """
        Get products from Shopify store.

        Args:
            store_url: Shopify store URL
            access_token: Shopify access token
            limit: Maximum number of products to retrieve

        Returns:
            List of product dictionaries
        """
        if not self.api_client:
            logger.error("API client not initialized")
            return []

        try:
            async with self.api_client:
                products = await self.api_client.get_products(
                    store_url, access_token, limit
                )

                if self.metrics:
                    self.metrics.record_api_request(
                        endpoint="/admin/api/products.json",
                        success=len(products) > 0,
                        response_time=0.0,  # Would be calculated in actual implementation
                    )

                return products

        except Exception as e:
            logger.error(f"Failed to get products: {e}")
            return []

    async def import_products(
        self,
        db: Session,
        store_url: str,
        access_token: str,
        generate_embeddings: bool = True,
        generate_image_embeddings: bool = False,
        store_id: Optional[str] = None,
        import_id: Optional[str] = None,
        limit: Optional[int] = 250,
    ) -> ImportResult:
        """
        Import products from Shopify store.

        Args:
            db: Database session
            store_url: Shopify store URL
            access_token: Shopify access token
            generate_embeddings: Whether to generate embeddings
            generate_image_embeddings: Whether to generate image embeddings
            store_id: Store identifier
            import_id: Import identifier
            limit: Maximum number of products to import

        Returns:
            ImportResult object with import results
        """
        start_time = time.time()
        imported_count = 0
        failed_count = 0
        errors = []

        try:
            # Test connection first
            connection_test = await self.test_connection(store_url, access_token)
            if not connection_test["success"]:
                return ImportResult(
                    success=False,
                    imported_count=0,
                    failed_count=0,
                    errors=[connection_test["error"]],
                    message=f"Connection failed: {connection_test['error']}",
                    shop_name=None,
                    response_time=time.time() - start_time,
                    import_id=import_id,
                    new_or_updated={},
                )

            shop_name = connection_test["shop_name"]

            # Record import start
            if self.metrics and import_id:
                self.metrics.record_import_start(import_id, store_id)

            # Get products
            products = await self.get_products(store_url, access_token, limit or 250)
            if not products:
                return ImportResult(
                    success=False,
                    imported_count=0,
                    failed_count=0,
                    errors=["No products found"],
                    message="No products found in store",
                    shop_name=shop_name,
                    response_time=time.time() - start_time,
                    import_id=import_id,
                    new_or_updated={},
                )

            # Parse products
            if not self.product_parser:
                return ImportResult(
                    success=False,
                    imported_count=0,
                    failed_count=0,
                    errors=["Product parser not initialized"],
                    message="Product parser not initialized",
                    shop_name=shop_name,
                    response_time=time.time() - start_time,
                    import_id=import_id,
                    new_or_updated={},
                )

            parsed_products = self.product_parser.parse_products_batch(products)

            # Process products in batches
            batch_size = self.config.batch_size
            total_batches = (len(parsed_products) + batch_size - 1) // batch_size

            for i in range(0, len(parsed_products), batch_size):
                batch = parsed_products[i : i + batch_size]
                batch_number = (i // batch_size) + 1

                logger.info(
                    f"Processing batch {batch_number}/{total_batches} ({len(batch)} products)"
                )

                try:
                    batch_result = await self._process_product_batch(
                        db,
                        batch,
                        generate_embeddings,
                        generate_image_embeddings,
                        store_id,
                    )

                    imported_count += batch_result["imported_count"]
                    failed_count += batch_result["failed_count"]
                    errors.extend(batch_result["errors"])

                except Exception as e:
                    error_msg = f"Failed to process batch {batch_number}: {e}"
                    logger.error(error_msg)
                    errors.append(error_msg)
                    failed_count += len(batch)

            # Record import completion
            if self.metrics and import_id:
                self.metrics.record_import_completion(
                    import_id, True, imported_count, time.time() - start_time
                )

            response_time = time.time() - start_time
            message = (
                f"Successfully imported {imported_count} products from {shop_name}"
            )

            if failed_count > 0:
                message += f" ({failed_count} failed)"

            return ImportResult(
                success=True,
                imported_count=imported_count,
                failed_count=failed_count,
                errors=errors,
                message=message,
                shop_name=shop_name,
                response_time=response_time,
                import_id=import_id,
                new_or_updated={"new": imported_count, "updated": 0},  # Simplified
            )

        except Exception as e:
            error_msg = f"Import failed: {e}"
            logger.error(error_msg)

            if self.metrics and import_id:
                self.metrics.record_import_completion(
                    import_id, False, 0, time.time() - start_time, str(e)
                )

            return ImportResult(
                success=False,
                imported_count=imported_count,
                failed_count=failed_count,
                errors=errors + [error_msg],
                message=error_msg,
                shop_name=None,
                response_time=time.time() - start_time,
                import_id=import_id,
                new_or_updated={},
            )

    async def _process_product_batch(
        self,
        db: Session,
        parsed_products: List[ParsedProduct],
        generate_embeddings: bool,
        generate_image_embeddings: bool,
        store_id: Optional[str],
    ) -> Dict[str, Any]:
        """
        Process a batch of parsed products.

        Args:
            db: Database session
            parsed_products: List of parsed products
            generate_embeddings: Whether to generate embeddings
            generate_image_embeddings: Whether to generate image embeddings
            store_id: Store identifier

        Returns:
            Dictionary with batch processing results
        """
        imported_count = 0
        failed_count = 0
        errors = []

        for parsed_product in parsed_products:
            try:
                # Validate product
                validation = self.product_parser.validate_product(parsed_product)
                if not validation["is_valid"]:
                    errors.extend(validation["errors"])
                    failed_count += 1
                    continue

                # Create product data
                product_data = self._create_product_data(parsed_product, store_id)

                # Generate embeddings if requested
                if generate_embeddings:
                    try:
                        searchable_text = self.product_parser.extract_searchable_text(
                            parsed_product
                        )
                        embedding = await generate_embedding(searchable_text)
                        product_data["embedding"] = embedding
                    except Exception as e:
                        logger.warning(
                            f"Failed to generate embedding for product {parsed_product.shopify_id}: {e}"
                        )

                # Generate image embeddings if requested
                if generate_image_embeddings and parsed_product.image_url:
                    try:
                        image_embedding = await generate_batch_image_embeddings(
                            [parsed_product.image_url]
                        )
                        if image_embedding:
                            product_data["image_embedding"] = image_embedding[0]
                    except Exception as e:
                        logger.warning(
                            f"Failed to generate image embedding for product {parsed_product.shopify_id}: {e}"
                        )

                # Save to database
                product = Product(**product_data)
                db.add(product)
                imported_count += 1

                # Ensure vector embedding using current model (lazy re-embed for new items)
                try:
                    EmbeddingUtils().ensure_product_embedding(db, product, force=False)
                except Exception as e:
                    logger.warning(
                        f"Embedding ensure failed for product {parsed_product.shopify_id}: {e}"
                    )

            except Exception as e:
                error_msg = (
                    f"Failed to process product {parsed_product.shopify_id}: {e}"
                )
                logger.error(error_msg)
                errors.append(error_msg)
                failed_count += 1

        # Commit batch
        try:
            db.commit()
        except Exception as e:
            db.rollback()
            error_msg = f"Failed to commit batch: {e}"
            logger.error(error_msg)
            errors.append(error_msg)
            failed_count += len(parsed_products)
            imported_count = 0

        return {
            "imported_count": imported_count,
            "failed_count": failed_count,
            "errors": errors,
        }

    def _create_product_data(
        self, parsed_product: ParsedProduct, store_id: Optional[str]
    ) -> Dict[str, Any]:
        """
        Create product data for database insertion.

        Args:
            parsed_product: ParsedProduct object
            store_id: Store identifier

        Returns:
            Dictionary with product data
        """
        return {
            "shopify_id": parsed_product.shopify_id,
            "title": parsed_product.title,
            "description": parsed_product.description,
            "vendor": parsed_product.vendor,
            "product_type": parsed_product.product_type,
            "seo_title": parsed_product.seo_title,
            "seo_description": parsed_product.seo_description,
            "product_attributes": parsed_product.product_attributes,
            "stock_status": parsed_product.stock_status,
            "sku": parsed_product.sku,
            "barcode": parsed_product.barcode,
            "status": parsed_product.status,
            "tags": parsed_product.tags,
            "price": parsed_product.price,
            "image_url": parsed_product.image_url,
            "store_id": store_id,
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
        }

    def get_metrics_summary(self) -> Dict[str, Any]:
        """
        Get metrics summary.

        Returns:
            Dictionary with metrics summary
        """
        if not self.metrics:
            return {"error": "Metrics not initialized"}

        return self.metrics.get_metrics_summary()

    def get_health_status(self) -> Dict[str, Any]:
        """
        Get health status.

        Returns:
            Dictionary with health status
        """
        if not self.metrics:
            return {"status": "unknown", "issues": ["Metrics not initialized"]}

        return self.metrics.get_health_status()
