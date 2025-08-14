#!/usr/bin/env python3
"""
Debug script to test search functionality.
"""

import os
import sys
import logging

# Add the ai_shopify_search directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'ai_shopify_search'))

from ai_shopify_search.core.database import get_db
from ai_shopify_search.core.models import Product
from sqlalchemy import or_

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def debug_search():
    """Debug the search functionality."""
    try:
        db = next(get_db())
        
        # Test 1: Check if products exist
        total_products = db.query(Product).count()
        print(f"Total products in database: {total_products}")
        
        # Test 2: Check products with active status
        active_products = db.query(Product).filter(Product.status == "active").count()
        print(f"Active products: {active_products}")
        
        # Test 3: Search for "stoel"
        query = "stoel"
        search_conditions = []
        search_conditions.append(Product.title.ilike(f"%{query}%"))
        search_conditions.append(Product.description.ilike(f"%{query}%"))
        search_conditions.append(Product.vendor.ilike(f"%{query}%"))
        search_conditions.append(Product.product_type.ilike(f"%{query}%"))
        
        # Combine conditions with OR
        products_query = db.query(Product).filter(
            Product.status == "active"
        ).filter(or_(*search_conditions))
        
        matching_products = products_query.all()
        print(f"\nProducts matching '{query}': {len(matching_products)}")
        
        for product in matching_products:
            print(f"- {product.title} (€{product.price})")
            print(f"  Description: {product.description}")
            print(f"  Vendor: {product.vendor}")
            print(f"  Type: {product.product_type}")
        
        # Test 4: Search for "moderne"
        query2 = "moderne"
        search_conditions2 = []
        search_conditions2.append(Product.title.ilike(f"%{query2}%"))
        search_conditions2.append(Product.description.ilike(f"%{query2}%"))
        search_conditions2.append(Product.vendor.ilike(f"%{query2}%"))
        search_conditions2.append(Product.product_type.ilike(f"%{query2}%"))
        
        products_query2 = db.query(Product).filter(
            Product.status == "active"
        ).filter(or_(*search_conditions2))
        
        matching_products2 = products_query2.all()
        print(f"\nProducts matching '{query2}': {len(matching_products2)}")
        
        for product in matching_products2:
            print(f"- {product.title} (€{product.price})")
        
        db.close()
        
    except Exception as e:
        logger.error(f"Error in debug search: {e}")
        raise

if __name__ == "__main__":
    debug_search()
