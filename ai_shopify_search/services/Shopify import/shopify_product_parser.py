#!/usr/bin/env python3
"""
Shopify Product Parser Module

This module provides product parsing and data extraction functionality for Shopify operations.
Extracted from shopify_import_service.py for better modularity.
"""

import logging
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Constants
DEFAULT_PRICE = 0.0
DEFAULT_WEIGHT = 0.0
DEFAULT_INVENTORY_QUANTITY = 0


@dataclass
class ParsedProduct:
    """Parsed product data structure."""

    shopify_id: str
    title: str
    description: Optional[str]
    vendor: Optional[str]
    product_type: Optional[str]
    seo_title: Optional[str]
    seo_description: Optional[str]
    product_attributes: Dict[str, Any]
    stock_status: str
    sku: Optional[str]
    barcode: Optional[str]
    status: str
    tags: List[str]
    price: float
    image_url: Optional[str]
    variants: List[Dict[str, Any]]
    images: List[Dict[str, Any]]


class ShopifyProductParser:
    """
    Parser for Shopify product data.

    Provides comprehensive parsing and data extraction for Shopify products.
    """

    def __init__(self):
        """Initialize the Shopify product parser."""
        logger.info("Initialized ShopifyProductParser")

    def parse_shopify_product(self, shopify_product: Dict[str, Any]) -> ParsedProduct:
        """
        Parse a Shopify product into a structured format.

        Args:
            shopify_product: Raw Shopify product data

        Returns:
            ParsedProduct object with structured data
        """
        try:
            # Extract basic fields
            basic_fields = self._extract_basic_fields(shopify_product)

            # Extract SEO fields
            seo_fields = self._extract_seo_fields(shopify_product)

            # Extract variant data
            variants = shopify_product.get("variants", [])
            variant_data = self._extract_variant_data(variants)

            # Extract product attributes
            product_attributes = self._extract_product_attributes(variants)

            # Extract image data
            image_data = self._extract_image_data(shopify_product)

            # Extract tag attributes
            tag_attributes = self._extract_tag_attributes(shopify_product)

            # Create parsed product
            parsed_product = ParsedProduct(
                shopify_id=str(shopify_product.get("id", "")),
                title=basic_fields.get("title", ""),
                description=basic_fields.get("description"),
                vendor=basic_fields.get("vendor"),
                product_type=basic_fields.get("product_type"),
                seo_title=seo_fields.get("seo_title"),
                seo_description=seo_fields.get("seo_description"),
                product_attributes=product_attributes,
                stock_status=basic_fields.get("stock_status", "unknown"),
                sku=basic_fields.get("sku"),
                barcode=basic_fields.get("barcode"),
                status=basic_fields.get("status", "active"),
                tags=tag_attributes.get("tags", []),
                price=variant_data.get("price", DEFAULT_PRICE),
                image_url=image_data.get("primary_image_url"),
                variants=variants,
                images=image_data.get("images", []),
            )

            logger.debug(f"Successfully parsed product: {parsed_product.title}")
            return parsed_product

        except Exception as e:
            logger.error(f"Failed to parse Shopify product: {e}")
            raise

    def _extract_basic_fields(self, shopify_product: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract basic fields from Shopify product.

        Args:
            shopify_product: Raw Shopify product data

        Returns:
            Dictionary with basic fields
        """
        basic_fields = {
            "title": shopify_product.get("title", ""),
            "description": shopify_product.get("body_html"),
            "vendor": shopify_product.get("vendor"),
            "product_type": shopify_product.get("product_type"),
            "status": shopify_product.get("status", "active"),
            "sku": None,
            "barcode": None,
            "stock_status": "unknown",
        }

        # Extract SKU and barcode from first variant
        variants = shopify_product.get("variants", [])
        if variants:
            first_variant = variants[0]
            basic_fields["sku"] = first_variant.get("sku")
            basic_fields["barcode"] = first_variant.get("barcode")

            # Determine stock status
            inventory_quantity = first_variant.get("inventory_quantity", 0)
            if inventory_quantity > 0:
                basic_fields["stock_status"] = "in_stock"
            else:
                basic_fields["stock_status"] = "out_of_stock"

        return basic_fields

    def _extract_seo_fields(self, shopify_product: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract SEO fields from Shopify product.

        Args:
            shopify_product: Raw Shopify product data

        Returns:
            Dictionary with SEO fields
        """
        seo_fields = {
            "seo_title": shopify_product.get("seo", {}).get("title"),
            "seo_description": shopify_product.get("seo", {}).get("description"),
        }

        # Fallback to product title if no SEO title
        if not seo_fields["seo_title"]:
            seo_fields["seo_title"] = shopify_product.get("title")

        return seo_fields

    def _extract_variant_data(self, variants: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Extract variant data from Shopify product variants.

        Args:
            variants: List of Shopify product variants

        Returns:
            Dictionary with variant data
        """
        if not variants:
            return {"price": DEFAULT_PRICE, "weight": DEFAULT_WEIGHT}

        # Get price from first variant
        first_variant = variants[0]
        price = float(first_variant.get("price", DEFAULT_PRICE))
        weight = float(first_variant.get("weight", DEFAULT_WEIGHT))

        # Calculate average price if multiple variants
        if len(variants) > 1:
            total_price = sum(float(v.get("price", 0)) for v in variants)
            price = total_price / len(variants)

        return {"price": price, "weight": weight, "variant_count": len(variants)}

    def _extract_product_attributes(
        self, variants: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Extract product attributes from variants.

        Args:
            variants: List of Shopify product variants

        Returns:
            Dictionary with product attributes
        """
        attributes = {"sizes": [], "colors": [], "materials": [], "styles": []}

        for variant in variants:
            # Extract size
            if variant.get("option1"):
                attributes["sizes"].append(variant["option1"])

            # Extract color
            if variant.get("option2"):
                attributes["colors"].append(variant["option2"])

            # Extract material/style
            if variant.get("option3"):
                attributes["materials"].append(variant["option3"])

        # Remove duplicates
        for key in attributes:
            attributes[key] = list(set(attributes[key]))

        return attributes

    def _extract_image_data(self, shopify_product: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract image data from Shopify product.

        Args:
            shopify_product: Raw Shopify product data

        Returns:
            Dictionary with image data
        """
        images = shopify_product.get("images", [])
        primary_image_url = None

        if images:
            # Get primary image (first image or image with position 1)
            primary_image = next(
                (img for img in images if img.get("position") == 1), images[0]
            )
            primary_image_url = primary_image.get("src")

        return {
            "primary_image_url": primary_image_url,
            "images": images,
            "image_count": len(images),
        }

    def _extract_tag_attributes(
        self, shopify_product: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Extract tag attributes from Shopify product.

        Args:
            shopify_product: Raw Shopify product data

        Returns:
            Dictionary with tag attributes
        """
        tags = shopify_product.get("tags", "")

        # Convert comma-separated tags to list
        if isinstance(tags, str):
            tag_list = [tag.strip() for tag in tags.split(",") if tag.strip()]
        elif isinstance(tags, list):
            tag_list = tags
        else:
            tag_list = []

        return {"tags": tag_list, "tag_count": len(tag_list)}

    def parse_products_batch(
        self, shopify_products: List[Dict[str, Any]]
    ) -> List[ParsedProduct]:
        """
        Parse a batch of Shopify products.

        Args:
            shopify_products: List of raw Shopify product data

        Returns:
            List of ParsedProduct objects
        """
        parsed_products = []

        for i, product in enumerate(shopify_products):
            try:
                parsed_product = self.parse_shopify_product(product)
                parsed_products.append(parsed_product)

                if (i + 1) % 100 == 0:
                    logger.info(f"Parsed {i + 1}/{len(shopify_products)} products")

            except Exception as e:
                logger.error(f"Failed to parse product {i + 1}: {e}")
                continue

        logger.info(
            f"Successfully parsed {len(parsed_products)}/{len(shopify_products)} products"
        )
        return parsed_products

    def validate_product(self, parsed_product: ParsedProduct) -> Dict[str, Any]:
        """
        Validate a parsed product.

        Args:
            parsed_product: ParsedProduct object to validate

        Returns:
            Dictionary with validation results
        """
        validation_errors = []
        warnings = []

        # Required fields validation
        if not parsed_product.title:
            validation_errors.append("Missing title")

        if not parsed_product.shopify_id:
            validation_errors.append("Missing Shopify ID")

        # Price validation
        if parsed_product.price < 0:
            validation_errors.append("Invalid price (negative)")
        elif parsed_product.price == 0:
            warnings.append("Price is zero")

        # Image validation
        if not parsed_product.image_url:
            warnings.append("No primary image")

        # Variant validation
        if not parsed_product.variants:
            warnings.append("No variants")

        return {
            "is_valid": len(validation_errors) == 0,
            "errors": validation_errors,
            "warnings": warnings,
            "error_count": len(validation_errors),
            "warning_count": len(warnings),
        }

    def get_product_summary(self, parsed_product: ParsedProduct) -> Dict[str, Any]:
        """
        Get a summary of parsed product data.

        Args:
            parsed_product: ParsedProduct object

        Returns:
            Dictionary with product summary
        """
        return {
            "shopify_id": parsed_product.shopify_id,
            "title": parsed_product.title,
            "vendor": parsed_product.vendor,
            "product_type": parsed_product.product_type,
            "price": parsed_product.price,
            "status": parsed_product.status,
            "stock_status": parsed_product.stock_status,
            "tag_count": len(parsed_product.tags),
            "variant_count": len(parsed_product.variants),
            "image_count": len(parsed_product.images),
            "has_description": bool(parsed_product.description),
            "has_seo_data": bool(
                parsed_product.seo_title or parsed_product.seo_description
            ),
        }

    def extract_searchable_text(self, parsed_product: ParsedProduct) -> str:
        """
        Extract searchable text from parsed product.

        Args:
            parsed_product: ParsedProduct object

        Returns:
            Searchable text string
        """
        searchable_parts = []

        # Add title
        if parsed_product.title:
            searchable_parts.append(parsed_product.title)

        # Add description
        if parsed_product.description:
            searchable_parts.append(parsed_product.description)

        # Add vendor
        if parsed_product.vendor:
            searchable_parts.append(parsed_product.vendor)

        # Add product type
        if parsed_product.product_type:
            searchable_parts.append(parsed_product.product_type)

        # Add tags
        if parsed_product.tags:
            searchable_parts.extend(parsed_product.tags)

        # Add SEO data
        if parsed_product.seo_title:
            searchable_parts.append(parsed_product.seo_title)

        if parsed_product.seo_description:
            searchable_parts.append(parsed_product.seo_description)

        return " ".join(searchable_parts)

    def get_product_metadata(self, parsed_product: ParsedProduct) -> Dict[str, Any]:
        """
        Get metadata for the parsed product.

        Args:
            parsed_product: ParsedProduct object

        Returns:
            Dictionary with product metadata
        """
        return {
            "shopify_id": parsed_product.shopify_id,
            "title": parsed_product.title,
            "vendor": parsed_product.vendor,
            "product_type": parsed_product.product_type,
            "tags": parsed_product.tags,
            "price": parsed_product.price,
            "status": parsed_product.status,
            "stock_status": parsed_product.stock_status,
            "image_url": parsed_product.image_url,
            "variant_count": len(parsed_product.variants),
            "image_count": len(parsed_product.images),
            "product_attributes": parsed_product.product_attributes,
        }
