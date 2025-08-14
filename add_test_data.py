#!/usr/bin/env python3
"""
Script to add test data to the database.
"""

import os
import sys
import logging
from datetime import datetime

# Add the ai_shopify_search directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'ai_shopify_search'))

from ai_shopify_search.core.database import get_db
from ai_shopify_search.core.models import StoreRegistry, Product

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def add_test_data():
    """Add test data to the database."""
    try:
        # Get database session
        db = next(get_db())
        
        # Add test store
        logger.info("Adding test store...")
        test_store = StoreRegistry(
            store_id="test-store",
            store_name="Test Store",
            shopify_domain="test-store.myshopify.com",
            is_active=True,
            store_type="demo",
            plan_type="basic"
        )
        db.add(test_store)
        db.commit()
        logger.info("✅ Test store added successfully!")
        
        # Add test products
        logger.info("Adding test products...")
        test_products = [
            Product(
                store_id="test-store",
                shopify_id="1",
                title="Moderne Eetkamerstoel",
                description="Een elegante eetkamerstoel met moderne design. Perfect voor elke eetkamer.",
                vendor="Interieur Haven",
                product_type="Stoelen",
                price=299.99,
                image_url="https://example.com/stoel1.jpg",
                tags=["stoel", "eetkamer", "modern", "hout"],
                status="active"
            ),
            Product(
                store_id="test-store",
                shopify_id="2",
                title="Comfortabele Fauteuil",
                description="Een comfortabele fauteuil voor in de woonkamer. Ideaal om te ontspannen.",
                vendor="Interieur Haven",
                product_type="Stoelen",
                price=599.99,
                image_url="https://example.com/stoel2.jpg",
                tags=["stoel", "fauteuil", "comfort", "woonkamer"],
                status="active"
            ),
            Product(
                store_id="test-store",
                shopify_id="3",
                title="Bureau Stoel",
                description="Een ergonomische bureau stoel voor optimaal comfort tijdens het werken.",
                vendor="Interieur Haven",
                product_type="Stoelen",
                price=199.99,
                image_url="https://example.com/stoel3.jpg",
                tags=["stoel", "bureau", "ergonomisch", "werken"],
                status="active"
            ),
            Product(
                store_id="test-store",
                shopify_id="4",
                title="Tuin Stoel",
                description="Een duurzame tuin stoel van weerbestendig materiaal.",
                vendor="Interieur Haven",
                product_type="Stoelen",
                price=149.99,
                image_url="https://example.com/stoel4.jpg",
                tags=["stoel", "tuin", "duurzaam", "buiten"],
                status="active"
            ),
            Product(
                store_id="test-store",
                shopify_id="5",
                title="Bar Stoel",
                description="Een stijlvolle bar stoel voor in de keuken of bar.",
                vendor="Interieur Haven",
                product_type="Stoelen",
                price=89.99,
                image_url="https://example.com/stoel5.jpg",
                tags=["stoel", "bar", "keuken", "stijlvol"],
                status="active"
            )
        ]
        
        for product in test_products:
            db.add(product)
        
        db.commit()
        logger.info(f"✅ {len(test_products)} test products added successfully!")
        
        # Verify data
        store_count = db.query(StoreRegistry).count()
        product_count = db.query(Product).count()
        
        logger.info(f"📊 Database summary:")
        logger.info(f"  - Stores: {store_count}")
        logger.info(f"  - Products: {product_count}")
        
        db.close()
        
    except Exception as e:
        logger.error(f"❌ Error adding test data: {e}")
        raise

if __name__ == "__main__":
    add_test_data()
