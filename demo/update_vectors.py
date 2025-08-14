#!/usr/bin/env python3
"""
Update Vector Columns
Convert JSON embeddings to PostgreSQL VECTOR format
"""

import os
import json
import psycopg2
from dotenv import load_dotenv

# Load environment variables
load_dotenv('ai_shopify_search/.env')

# Database connection
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://bartwingelaar@localhost/findly')

def main():
    print("🚀 Starting vector column update...")
    
    try:
        # Connect to database
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        
        # Get products with text embeddings but no vector embeddings
        cur.execute("""
            SELECT id, title, text_embedding
            FROM products 
            WHERE store_id = 'test-store' 
            AND text_embedding IS NOT NULL
            AND combined_embedding_vector IS NULL
            ORDER BY id
        """)
        
        products = cur.fetchall()
        print(f"Found {len(products)} products needing vector conversion")
        
        success_count = 0
        
        for i, (product_id, title, text_embedding) in enumerate(products):
            try:
                # Convert JSON embedding to list
                if isinstance(text_embedding, str):
                    embedding = json.loads(text_embedding)
                elif isinstance(text_embedding, list):
                    embedding = text_embedding
                else:
                    print(f"❌ Unknown embedding format for product {product_id}")
                    continue
                
                # Convert to vector format
                vector_str = '[' + ','.join(map(str, embedding)) + ']'
                
                print(f"Processing {i+1}/{len(products)}: {title[:50]}... (dim: {len(embedding)})")
                
                # Update vector column
                cur.execute("""
                    UPDATE products 
                    SET combined_embedding_vector = %s,
                        updated_at = NOW()
                    WHERE id = %s
                """, [vector_str, product_id])
                
                success_count += 1
                
                # Commit every 25 products
                if (i + 1) % 25 == 0:
                    conn.commit()
                    print(f"Committed batch {(i + 1) // 25}")
                    
            except Exception as e:
                print(f"❌ Error processing product {product_id}: {e}")
                continue
        
        # Final commit
        conn.commit()
        
        print(f"\n🎉 Completed! {success_count}/{len(products)} vectors updated")
        
        # Verify results
        cur.execute("""
            SELECT COUNT(*) as total,
                   COUNT(text_embedding) as with_text,
                   COUNT(combined_embedding_vector) as with_vector
            FROM products 
            WHERE store_id = 'test-store'
        """)
        
        total, with_text, with_vector = cur.fetchone()
        print(f"📊 Verification:")
        print(f"   Total products: {total}")
        print(f"   With text embeddings: {with_text}")
        print(f"   With vector embeddings: {with_vector}")
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
