#!/usr/bin/env python3
"""
Embeddings Generator voor Broeken Demo Data
Genereert text embeddings voor alle 150 broeken producten
"""

import os
import sys
import json
import asyncio
from datetime import datetime
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_shopify_search.core.config import DATABASE_URL
from ai_shopify_search.core.embeddings import generate_embedding, generate_batch_embeddings, build_embedding_text
from ai_shopify_search.utils.embedding_utils import EmbeddingUtils
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Database connection
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class BroekenEmbeddingGenerator:
    """Generate embeddings for broeken demo products"""
    
    def __init__(self):
        self.db = SessionLocal()
        self.embedding_utils = EmbeddingUtils(max_retries=3, retry_delay=2.0)
        self.stats = {
            'total_products': 0,
            'embeddings_generated': 0,
            'embeddings_failed': 0,
            'batch_processed': 0
        }
    
    def get_products_without_embeddings(self):
        """Get all products that need embeddings"""
        try:
            query = text("""
                SELECT id, title, description, vendor, product_type, 
                       seo_title, seo_description, product_attributes, 
                       tags, price, image_url
                FROM products 
                WHERE store_id = 'test-store' 
                AND (text_embedding IS NULL OR text_embedding = 'null'::jsonb)
                ORDER BY id
            """)
            
            result = self.db.execute(query)
            products = []
            
            for row in result:
                products.append({
                    'id': row[0],
                    'title': row[1],
                    'description': row[2],
                    'vendor': row[3],
                    'product_type': row[4],
                    'seo_title': row[5],
                    'seo_description': row[6],
                    'product_attributes': row[7] if isinstance(row[7], dict) else (json.loads(row[7]) if row[7] else {}),
                    'tags': row[8] if isinstance(row[8], list) else (json.loads(row[8]) if row[8] else []),
                    'price': row[9],
                    'image_url': row[10]
                })
            
            self.stats['total_products'] = len(products)
            logger.info(f"Found {len(products)} products needing embeddings")
            return products
            
        except Exception as e:
            logger.error(f"Error getting products: {e}")
            return []
    
    def build_embedding_text_for_product(self, product):
        """Build comprehensive text for embedding generation"""
        try:
            # Build rich embedding text using all product data
            embedding_text = build_embedding_text(
                title=product['title'],
                description=product['description'],
                vendor=product['vendor'],
                product_type=product['product_type'],
                seo_title=product['seo_title'],
                seo_description=product['seo_description'],
                product_attributes=product['product_attributes'],
                tags=product['tags'],
                price=product['price']
            )
            
            # Add conversational AI specific text for broeken
            attributes = product['product_attributes']
            conversational_text = []
            
            # Size information
            if 'size_letter' in attributes:
                conversational_text.append(f"Maat {attributes['size_letter']}")
            if 'size_us' in attributes:
                conversational_text.append(f"Size {attributes['size_us']}")
            if 'size_eu' in attributes:
                conversational_text.append(f"EU maat {attributes['size_eu']}")
            
            # Fit and style
            if 'fit_type' in attributes:
                fit_descriptions = {
                    'skinny': 'strakke pasvorm nauwsluitend',
                    'slim': 'slanke pasvorm strak maar comfortabel',
                    'regular': 'normale pasvorm niet te strak niet te ruim',
                    'relaxed': 'ruime pasvorm comfortabel',
                    'loose': 'wijde pasvorm baggy',
                    'oversized': 'extra ruime pasvorm oversized'
                }
                if attributes['fit_type'] in fit_descriptions:
                    conversational_text.append(fit_descriptions[attributes['fit_type']])
            
            # Color descriptions
            if 'color' in attributes:
                color_descriptions = {
                    'light_blue': 'licht blauw lichte was vintage look',
                    'medium_blue': 'medium blauw standaard jeans kleur',
                    'dark_blue': 'donker blauw donkere was bijna zwart',
                    'black': 'zwart zwarte kleur',
                    'grey': 'grijs grijze kleur',
                    'white': 'wit witte kleur',
                    'brown': 'bruin bruine kleur',
                    'navy': 'navy donkerblauw marine',
                    'khaki': 'khaki beige zandkleur',
                    'stone_wash': 'stone wash steenwas vintage'
                }
                if attributes['color'] in color_descriptions:
                    conversational_text.append(color_descriptions[attributes['color']])
            
            # Style and occasion
            if 'style' in attributes:
                conversational_text.append(f"{attributes['style']} stijl")
            if 'occasion' in attributes:
                conversational_text.append(f"geschikt voor {attributes['occasion']}")
            
            # Material and comfort
            if 'material' in attributes:
                conversational_text.append(f"materiaal {attributes['material']}")
            if 'stretch_percentage' in attributes and attributes['stretch_percentage'] > 0:
                conversational_text.append(f"stretch {attributes['stretch_percentage']}% rekbaar elastisch")
            
            # Rise type
            if 'rise_type' in attributes:
                rise_descriptions = {
                    'low': 'lage taille low rise',
                    'mid': 'middelhoge taille mid rise',
                    'high': 'hoge taille high rise',
                    'ultra_high': 'zeer hoge taille ultra high rise'
                }
                if attributes['rise_type'] in rise_descriptions:
                    conversational_text.append(rise_descriptions[attributes['rise_type']])
            
            # Combine all text
            final_text = f"{embedding_text} {' '.join(conversational_text)}"
            
            logger.debug(f"Built embedding text for product {product['id']}: {final_text[:100]}...")
            return final_text
            
        except Exception as e:
            logger.error(f"Error building embedding text for product {product['id']}: {e}")
            return product['title']  # Fallback to just title
    
    async def generate_embeddings_batch(self, products, batch_size=10):
        """Generate embeddings in batches for efficiency"""
        logger.info(f"Starting batch embedding generation for {len(products)} products")
        
        for i in range(0, len(products), batch_size):
            batch = products[i:i + batch_size]
            batch_num = (i // batch_size) + 1
            total_batches = (len(products) + batch_size - 1) // batch_size
            
            logger.info(f"Processing batch {batch_num}/{total_batches} ({len(batch)} products)")
            
            try:
                # Build embedding texts for batch
                embedding_texts = []
                for product in batch:
                    text = self.build_embedding_text_for_product(product)
                    embedding_texts.append(text)
                
                # Generate batch embeddings
                logger.info(f"Generating embeddings for batch {batch_num}...")
                embeddings = generate_batch_embeddings(embedding_texts)
                
                if len(embeddings) != len(batch):
                    logger.warning(f"Batch {batch_num}: Expected {len(batch)} embeddings, got {len(embeddings)}")
                    # Fall back to individual generation
                    await self.generate_embeddings_individual(batch)
                    continue
                
                # Update database with embeddings
                for j, (product, embedding) in enumerate(zip(batch, embeddings)):
                    try:
                        if embedding and len(embedding) > 0:
                            # Update product with embeddings
                            update_query = text("""
                                UPDATE products 
                                SET text_embedding = :text_embedding,
                                    combined_embedding = :combined_embedding,
                                    updated_at = NOW()
                                WHERE id = :product_id
                            """)
                            
                            self.db.execute(update_query, {
                                'product_id': product['id'],
                                'text_embedding': json.dumps(embedding),
                                'combined_embedding': json.dumps(embedding)
                            })
                            
                            self.stats['embeddings_generated'] += 1
                            logger.debug(f"Updated product {product['id']} with embedding")
                            
                        else:
                            logger.warning(f"Empty embedding generated for product {product['id']}")
                            self.stats['embeddings_failed'] += 1
                            
                    except Exception as e:
                        logger.error(f"Error updating product {product['id']}: {e}")
                        self.stats['embeddings_failed'] += 1
                
                # Commit batch
                self.db.commit()
                self.stats['batch_processed'] += 1
                logger.info(f"✅ Completed batch {batch_num}/{total_batches}")
                
                # Small delay between batches to avoid rate limits
                if i + batch_size < len(products):
                    await asyncio.sleep(1)
                
            except Exception as e:
                logger.error(f"Error processing batch {batch_num}: {e}")
                self.db.rollback()
                # Try individual generation for this batch
                await self.generate_embeddings_individual(batch)
    
    async def generate_embeddings_individual(self, products):
        """Generate embeddings individually as fallback"""
        logger.info(f"Generating embeddings individually for {len(products)} products")
        
        for product in products:
            try:
                embedding_text = self.build_embedding_text_for_product(product)
                
                # Generate embedding with retry logic
                embedding = await self.embedding_utils.generate_embedding_with_retry(embedding_text)
                
                if embedding and len(embedding) > 0:
                    # Update database
                    update_query = text("""
                        UPDATE products 
                        SET text_embedding = :text_embedding,
                            combined_embedding = :combined_embedding,
                            updated_at = NOW()
                        WHERE id = :product_id
                    """)
                    
                    self.db.execute(update_query, {
                        'product_id': product['id'],
                        'text_embedding': json.dumps(embedding),
                        'combined_embedding': json.dumps(embedding)
                    })
                    
                    self.db.commit()
                    self.stats['embeddings_generated'] += 1
                    logger.info(f"✅ Generated embedding for product {product['id']}: {product['title'][:50]}...")
                    
                else:
                    logger.warning(f"Empty embedding for product {product['id']}")
                    self.stats['embeddings_failed'] += 1
                
                # Small delay to avoid rate limits
                await asyncio.sleep(0.5)
                
            except Exception as e:
                logger.error(f"Error generating embedding for product {product['id']}: {e}")
                self.stats['embeddings_failed'] += 1
                continue
    
    async def generate_all_embeddings(self):
        """Main function to generate all embeddings"""
        try:
            logger.info("🚀 Starting embedding generation for broeken products...")
            
            # Get products needing embeddings
            products = self.get_products_without_embeddings()
            
            if not products:
                logger.info("No products need embeddings!")
                return
            
            logger.info(f"Found {len(products)} products needing embeddings")
            
            # Generate embeddings in batches
            await self.generate_embeddings_batch(products, batch_size=10)
            
            # Print final stats
            logger.info("\n" + "="*60)
            logger.info("🎉 EMBEDDING GENERATION COMPLETED!")
            logger.info(f"📊 Total products processed: {self.stats['total_products']}")
            logger.info(f"✅ Embeddings generated: {self.stats['embeddings_generated']}")
            logger.info(f"❌ Embeddings failed: {self.stats['embeddings_failed']}")
            logger.info(f"📦 Batches processed: {self.stats['batch_processed']}")
            
            success_rate = (self.stats['embeddings_generated'] / self.stats['total_products']) * 100 if self.stats['total_products'] > 0 else 0
            logger.info(f"📈 Success rate: {success_rate:.1f}%")
            
            # Verify embeddings
            await self.verify_embeddings()
            
        except Exception as e:
            logger.error(f"Error in embedding generation: {e}")
        finally:
            self.db.close()
    
    async def verify_embeddings(self):
        """Verify generated embeddings"""
        try:
            # Count products with embeddings
            result = self.db.execute(text("""
                SELECT COUNT(*) as total,
                       COUNT(text_embedding) as with_text,
                       COUNT(combined_embedding_vector) as with_vector
                FROM products 
                WHERE store_id = 'test-store'
            """))
            
            row = result.fetchone()
            logger.info(f"\n📊 EMBEDDING VERIFICATION:")
            logger.info(f"   Total products: {row[0]}")
            logger.info(f"   With text embeddings: {row[1]}")
            logger.info(f"   With vector embeddings: {row[2]}")
            
            # Show sample embeddings
            result = self.db.execute(text("""
                SELECT id, title, 
                       CASE WHEN text_embedding IS NOT NULL THEN 'YES' ELSE 'NO' END as has_embedding,
                       CASE WHEN combined_embedding_vector IS NOT NULL THEN 'YES' ELSE 'NO' END as has_vector
                FROM products 
                WHERE store_id = 'test-store' 
                ORDER BY id 
                LIMIT 5
            """))
            
            logger.info(f"\n📋 SAMPLE PRODUCTS:")
            for row in result:
                logger.info(f"   ID {row[0]}: {row[1][:50]}... | Embedding: {row[2]} | Vector: {row[3]}")
            
        except Exception as e:
            logger.error(f"Error verifying embeddings: {e}")

async def main():
    """Main function"""
    generator = BroekenEmbeddingGenerator()
    await generator.generate_all_embeddings()

if __name__ == "__main__":
    asyncio.run(main())
