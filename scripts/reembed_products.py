#!/usr/bin/env python3
"""
Re-embed products in batches using the current embedding model (te3-small by default).

Usage:
  python scripts/reembed_products.py [--store-id STORE] [--limit N] [--batch-size M] [--force]

This script can be safely interrupted and re-run. It updates the products' combined_embedding_vector.
"""

import argparse
import logging

from sqlalchemy import and_

from ai_shopify_search.core.database import SessionLocal
from ai_shopify_search.core.models import Product
from ai_shopify_search.utils.embedding_utils import EmbeddingUtils

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("reembed")


def iter_products(session, store_id: str | None, limit: int | None):
    query = session.query(Product)
    if store_id:
        query = query.filter(Product.store_id == store_id)
    if limit:
        query = query.limit(limit)
    for p in query.yield_per(200):
        yield p


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--store-id", type=str, default=None)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--batch-size", type=int, default=100)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    utils = EmbeddingUtils()
    updated = 0
    processed = 0

    session = SessionLocal()
    try:
        batch = []
        for product in iter_products(session, args.store_id, args.limit):
            batch.append(product)
            if len(batch) >= args.batch_size:
                for p in batch:
                    if utils.ensure_product_embedding(session, p, force=args.force):
                        updated += 1
                    processed += 1
                logger.info(f"Processed {processed}, updated {updated}")
                batch = []

        # Flush remainder
        for p in batch:
            if utils.ensure_product_embedding(session, p, force=args.force):
                updated += 1
            processed += 1
        logger.info(f"Done. Processed {processed}, updated {updated}")

    finally:
        session.close()


if __name__ == "__main__":
    main()


