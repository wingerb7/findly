#!/usr/bin/env python3
"""
Eenvoudige Embeddings Generator voor Broeken
Direct SQL approach zonder complexe imports
"""

import os
import sys
import json
import psycopg2
from dotenv import load_dotenv
import openai

# Load environment variables from ai_shopify_search directory
load_dotenv('ai_shopify_search/.env')

# OpenAI setup
openai.api_key = os.getenv('OPENAI_API_KEY')
client = openai.OpenAI()

# Database connection
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://bartwingelaar@localhost/findly')

def generate_embedding(text):
    """Generate embedding using OpenAI"""
    try:
        response = client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )
        return response.data[0].embedding
    except Exception as e:
        print(f"Error generating embedding: {e}")
        return None

def main():
    print("🚀 Starting simple embeddings generation...")
    
    try:
        # Connect to database
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        
        # Get products without embeddings
        cur.execute("""
            SELECT id, title, description, vendor, product_type, tags, product_attributes
            FROM products 
            WHERE store_id = 'test-store' 
            AND text_embedding IS NULL
            ORDER BY id
        """)
        
        products = cur.fetchall()
        print(f"Found {len(products)} products needing embeddings")
        
        success_count = 0
        
        for i, product in enumerate(products):
            product_id, title, description, vendor, product_type, tags, attributes = product
            
            # Build embedding text
            embedding_text = f"{title} {vendor} {product_type}"
            if description:
                embedding_text += f" {description[:200]}"  # First 200 chars
            
            # Add tags
            if tags:
                tag_list = tags if isinstance(tags, list) else []
                embedding_text += f" {' '.join(tag_list[:10])}"  # First 10 tags
            
            print(f"Processing product {i+1}/{len(products)}: {title[:50]}...")
            
            # Generate embedding
            embedding = generate_embedding(embedding_text)
            
            if embedding:
                # Convert embedding to vector format for PostgreSQL
                vector_str = '[' + ','.join(map(str, embedding)) + ']'
                
                # Update database
                cur.execute("""
                    UPDATE products 
                    SET text_embedding = %s,
                        combined_embedding = %s,
                        combined_embedding_vector = %s,
                        updated_at = NOW()
                    WHERE id = %s
                """, [
                    json.dumps(embedding),
                    json.dumps(embedding),
                    vector_str,
                    product_id
                ])
                
                success_count += 1
                print(f"✅ Updated product {product_id}")
            else:
                print(f"❌ Failed to generate embedding for product {product_id}")
            
            # Commit every 10 products
            if (i + 1) % 10 == 0:
                conn.commit()
                print(f"Committed batch {(i + 1) // 10}")
        
        # Final commit
        conn.commit()
        
        print(f"\n🎉 Completed! {success_count}/{len(products)} embeddings generated")
        
        # Verify results
        cur.execute("""
            SELECT COUNT(*) as total,
                   COUNT(text_embedding) as with_embeddings
            FROM products 
            WHERE store_id = 'test-store'
        """)
        
        total, with_embeddings = cur.fetchone()
        print(f"📊 Verification: {with_embeddings}/{total} products have embeddings")
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
