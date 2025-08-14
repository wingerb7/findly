#!/usr/bin/env python3
"""
Import products from a JSON file into the main database with rich attributes.

JSON schema (list of products):
[
  {
    "store_id": "tech-hub",
    "shopify_id": "ext-123",
    "title": "Laptop X15",
    "description": "...",
    "vendor": "BrandX",
    "product_type": "Laptop",
    "price": 1299.0,
    "image_url": "https://...",
    "tags": ["laptop", "i7", "16gb", "ssd"],
    "status": "active",
    "product_attributes": {
      "specs": {"cpu": "Intel i7", "ram": "16GB", "storage": "512GB SSD"}
    }
  },
  ...
]
"""

import argparse
import json
import logging
import os
import sys
from typing import Any, Dict, List

# Ensure project root is on sys.path so `ai_shopify_search` package is importable
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from ai_shopify_search.core.database import get_db
from ai_shopify_search.core.models import Product, StoreRegistry
from ai_shopify_search.utils.embedding_utils import EmbeddingUtils


logger = logging.getLogger("import_products_json")
logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s:%(message)s")


def ensure_store(db, store_id: str, store_name: str | None = None) -> None:
    store = db.query(StoreRegistry).filter(StoreRegistry.store_id == store_id).first()
    if store:
        return
    store = StoreRegistry(
        store_id=store_id,
        store_name=store_name or store_id,
        is_active=True,
        store_type="demo",
        plan_type="basic",
    )
    db.add(store)
    db.commit()
    logger.info(f"Created store '{store_id}'")


def upsert_product(db, emb: EmbeddingUtils, record: Dict[str, Any]) -> int:
    required = ["store_id", "shopify_id", "title"]
    for key in required:
        if key not in record:
            raise ValueError(f"Missing required field: {key}")

    store_id = record["store_id"]
    shopify_id = str(record["shopify_id"])  # normalize

    ensure_store(db, store_id)

    existing: Product | None = (
        db.query(Product)
        .filter(Product.store_id == store_id, Product.shopify_id == shopify_id)
        .first()
    )

    if existing:
        p = existing
        logger.debug(f"Updating product {store_id}/{shopify_id}")
    else:
        p = Product(store_id=store_id, shopify_id=shopify_id)

    # Map simple fields safely
    p.title = record.get("title")
    p.description = record.get("description")
    p.vendor = record.get("vendor")
    p.product_type = record.get("product_type")
    p.seo_title = record.get("seo_title")
    p.seo_description = record.get("seo_description")
    p.product_attributes = record.get("product_attributes") or {}
    p.stock_status = record.get("stock_status")
    p.sku = record.get("sku")
    p.barcode = record.get("barcode")
    p.status = record.get("status") or "active"
    p.tags = record.get("tags") or []
    p.price = float(record["price"]) if record.get("price") is not None else None
    p.image_url = record.get("image_url")

    db.add(p)
    db.commit()

    # Ensure vector embedding present
    updated = emb.ensure_product_embedding(db, p, force=True)
    return p.id


def import_json(path: str) -> int:
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("JSON must be a list of product records")

    db = next(get_db())
    emb = EmbeddingUtils()
    count = 0
    for rec in data:
        try:
            upsert_product(db, emb, rec)
            count += 1
        except Exception as e:
            logger.error(f"Failed to upsert product: {e}")
            db.rollback()
    db.close()
    return count


def main():
    parser = argparse.ArgumentParser(description="Import products from JSON")
    parser.add_argument("json_path", help="Path to JSON file")
    args = parser.parse_args()
    inserted = import_json(args.json_path)
    logger.info(f"Imported/updated {inserted} products from {args.json_path}")


if __name__ == "__main__":
    main()


