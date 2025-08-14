#!/usr/bin/env python3
"""
Script to check the main Findly database structure and content.
"""

import os
import sys
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Add the ai_shopify_search directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'ai_shopify_search'))

from ai_shopify_search.core.config import DATABASE_URL

def get_database_info():
    """Get information about the main database."""
    
    # Main database
    print("🔍 CHECKING MAIN DATABASE")
    print("=" * 50)
    
    try:
        engine = create_engine(DATABASE_URL)
        inspector = inspect(engine)
        
        # Get all tables
        tables = inspector.get_table_names()
        print(f"📊 Main database tables: {len(tables)}")
        
        for table in tables:
            print(f"\n📋 Table: {table}")
            columns = inspector.get_columns(table)
            print(f"   Columns: {len(columns)}")
            
            for column in columns:
                nullable = "NULL" if column['nullable'] else "NOT NULL"
                default = f" DEFAULT {column['default']}" if column.get('default') else ""
                print(f"     - {column['name']}: {column['type']} {nullable}{default}")
        
        # Check for store registry
        if 'store_registry' in tables:
            print(f"\n🏪 STORE REGISTRY INFO")
            with engine.connect() as conn:
                result = conn.execute(text("SELECT store_id, store_name, store_type, is_active FROM store_registry"))
                stores = result.fetchall()
                print(f"   Found {len(stores)} stores:")
                for store in stores:
                    print(f"     - {store[0]} ({store[1]}) - Type: {store[2]} - Active: {store[3]}")
        
        # Check products in main database
        if 'products' in tables:
            print(f"\n📦 PRODUCTS INFO")
            with engine.connect() as conn:
                # Get total product count
                result = conn.execute(text("SELECT COUNT(*) as total FROM products"))
                total_products = result.fetchone()[0]
                print(f"   Total products: {total_products}")
                
                # Get products by store
                result = conn.execute(text("SELECT store_id, COUNT(*) as count FROM products GROUP BY store_id"))
                store_products = result.fetchall()
                print(f"   Products by store:")
                for store_id, count in store_products:
                    print(f"     - {store_id}: {count} products")
                
                # Show sample products
                if total_products > 0:
                    print(f"\n   Sample products:")
                    result = conn.execute(text("SELECT id, store_id, title, price, product_type FROM products ORDER BY id LIMIT 5"))
                    sample_products = result.fetchall()
                    for product in sample_products:
                        print(f"     - ID {product[0]}: {product[2]} ({product[4]}) - €{product[3]} - Store: {product[1]}")
        
        engine.dispose()
        
    except Exception as e:
        print(f"❌ Error connecting to main database: {e}")
    
    print("\n" + "=" * 50)
    print("✅ Database check completed!")

if __name__ == "__main__":
    get_database_info()
