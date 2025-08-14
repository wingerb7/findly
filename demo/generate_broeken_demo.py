#!/usr/bin/env python3
"""
Broeken Demo Data Generator
Generates 150 realistic pants/jeans products for conversational AI search testing
"""

import os
import sys
import json
import random
from datetime import datetime
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_shopify_search.core.config import DATABASE_URL
from ai_shopify_search.core.models import Product

# Database connection
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Product categories and variations
BROEK_TYPES = [
    "Skinny Jeans", "Straight Leg Jeans", "Bootcut Jeans", "Wide Leg Jeans", 
    "Mom Fit Jeans", "Boyfriend Jeans", "High Waist Jeans", "Cropped Jeans",
    "Distressed Jeans", "Vintage Jeans", "Modern Jeans", "Casual Jeans",
    "Chino Pants", "Leggings", "Joggers", "Shorts", "Formal Pants",
    "Athletic Pants", "Cargo Pants", "Palazzo Pants", "Culottes",
    "Flare Jeans", "Tapered Jeans", "Relaxed Fit Jeans", "Stretch Jeans"
]

COLORS = [
    {"name": "Light Blue", "code": "light_blue", "hex": "#ADD8E6"},
    {"name": "Medium Blue", "code": "medium_blue", "hex": "#4682B4"},
    {"name": "Dark Blue", "code": "dark_blue", "hex": "#191970"},
    {"name": "Black", "code": "black", "hex": "#000000"},
    {"name": "Grey", "code": "grey", "hex": "#808080"},
    {"name": "White", "code": "white", "hex": "#FFFFFF"},
    {"name": "Brown", "code": "brown", "hex": "#8B4513"},
    {"name": "Navy", "code": "navy", "hex": "#000080"},
    {"name": "Khaki", "code": "khaki", "hex": "#F0E68C"},
    {"name": "Stone Wash", "code": "stone_wash", "hex": "#B0C4DE"}
]

FITS = [
    {"name": "Skinny", "code": "skinny", "description": "Zeer strak, nauwsluitend"},
    {"name": "Slim", "code": "slim", "description": "Strak maar comfortabel"},
    {"name": "Regular", "code": "regular", "description": "Normale pasvorm"},
    {"name": "Relaxed", "code": "relaxed", "description": "Ruim en comfortabel"},
    {"name": "Loose", "code": "loose", "description": "Wijd en baggy"},
    {"name": "Oversized", "code": "oversized", "description": "Extra ruim"}
]

SIZES = {
    "EU": [36, 38, 40, 42, 44, 46, 48, 50, 52],
    "US": [28, 30, 32, 34, 36, 38, 40, 42, 44],
    "UK": [8, 10, 12, 14, 16, 18, 20, 22, 24],
    "LETTER": ["XS", "S", "M", "L", "XL", "XXL", "XXXL"]
}

VENDORS = ["Levi's", "Nike", "Adidas", "Wrangler", "Lee", "Calvin Klein", "Tommy Hilfiger", "GAP", "H&M", "Zara"]

MATERIALS = [
    "100% Cotton", "98% Cotton, 2% Elastane", "95% Cotton, 5% Elastane",
    "80% Cotton, 20% Polyester", "Cotton Blend", "Denim", "Stretch Denim",
    "Organic Cotton", "Recycled Cotton", "Premium Cotton"
]

def generate_product_attributes(product_type, color, fit, size_data):
    """Generate rich product attributes for conversational AI"""
    return {
        "size_eu": size_data["eu"],
        "size_us": size_data["us"],
        "size_uk": size_data["uk"],
        "size_letter": size_data["letter"],
        "waist_cm": size_data["waist_cm"],
        "inseam_cm": random.randint(76, 92),
        "fit_type": fit["code"],
        "color": color["code"],
        "color_hex": color["hex"],
        "rise_type": random.choice(["low", "mid", "high", "ultra_high"]),
        "length_type": random.choice(["ankle", "cropped", "regular", "long"]),
        "stretch_percentage": random.choice([0, 2, 5, 10]),
        "material": random.choice(MATERIALS),
        "wash_type": random.choice(["light_wash", "medium_wash", "dark_wash", "stone_washed", "vintage"]),
        "style": random.choice(["modern", "vintage", "casual", "formal", "trendy"]),
        "occasion": random.choice(["daily", "work", "evening", "sport", "casual"]),
        "season": random.choice(["spring", "summer", "autumn", "winter", "all_season"]),
        "care_instructions": "Machine wash cold, tumble dry low",
        "country_of_origin": random.choice(["Netherlands", "Turkey", "Bangladesh", "Vietnam", "China"])
    }

def generate_conversational_tags(product_type, color, fit, size_data, attributes):
    """Generate tags optimized for conversational AI search"""
    tags = []
    
    # Basic tags
    tags.extend(["broek", "pants", "jeans", "kleding", "fashion"])
    
    # Size tags
    tags.extend([
        f"maat_{size_data['letter'].lower()}",
        f"size_{size_data['us']}",
        f"eu_{size_data['eu']}",
        f"uk_{size_data['uk']}"
    ])
    
    # Color tags
    tags.extend([
        color["code"],
        color["name"].lower().replace(" ", "_"),
        f"kleur_{color['code']}"
    ])
    
    # Fit tags
    tags.extend([
        fit["code"],
        f"pasvorm_{fit['code']}",
        f"fit_{fit['code']}"
    ])
    
    # Conversational tags
    if fit["code"] in ["skinny", "slim"]:
        tags.extend(["strak", "nauwsluitend", "tight"])
    elif fit["code"] in ["relaxed", "loose", "oversized"]:
        tags.extend(["ruim", "comfortabel", "baggy", "wijd"])
    else:
        tags.extend(["normaal", "regulier", "standaard"])
    
    # Style tags
    tags.extend([
        attributes["style"],
        attributes["occasion"],
        attributes["wash_type"]
    ])
    
    # Special features
    if attributes["stretch_percentage"] > 0:
        tags.extend(["stretch", "rekbaar", "elastisch"])
    
    if "distressed" in product_type.lower() or "ripped" in product_type.lower():
        tags.extend(["gaten", "gescheurd", "distressed", "vintage"])
    
    if attributes["rise_type"] == "high":
        tags.extend(["hoge_taille", "high_waist"])
    
    return list(set(tags))  # Remove duplicates

def generate_description(product_type, color, fit, attributes):
    """Generate rich HTML description for conversational AI"""
    description = f"""
    <h2>{product_type} - {color['name']} - {fit['name']} Fit</h2>
    
    <p>Deze prachtige {product_type.lower()} in {color['name'].lower()} is perfect voor {attributes['occasion']} gelegenheden. 
    Met een {fit['name'].lower()} pasvorm biedt deze broek {fit['description'].lower()}.</p>
    
    <h3>Kenmerken:</h3>
    <ul>
        <li><strong>Pasvorm:</strong> {fit['name']} fit - {fit['description']}</li>
        <li><strong>Kleur:</strong> {color['name']}</li>
        <li><strong>Materiaal:</strong> {attributes['material']}</li>
        <li><strong>Stretch:</strong> {attributes['stretch_percentage']}% stretch</li>
        <li><strong>Taille:</strong> {attributes['rise_type'].title()} rise</li>
        <li><strong>Lengte:</strong> {attributes['length_type'].title()}</li>
        <li><strong>Was:</strong> {attributes['wash_type'].replace('_', ' ').title()}</li>
    </ul>
    
    <h3>Styling Tips:</h3>
    <p>Combineer deze {product_type.lower()} met een casual t-shirt voor een relaxte look, 
    of draag hem met een blouse voor een meer formele uitstraling. Perfect voor {attributes['season']} seizoen.</p>
    
    <h3>Verzorging:</h3>
    <p>{attributes['care_instructions']}</p>
    """
    
    return description.strip()

def generate_size_mapping():
    """Generate size mapping for all size systems"""
    size_mappings = []
    
    for i in range(len(SIZES["EU"])):
        if i < len(SIZES["US"]) and i < len(SIZES["UK"]) and i < len(SIZES["LETTER"]):
            size_mappings.append({
                "eu": SIZES["EU"][i],
                "us": SIZES["US"][i],
                "uk": SIZES["UK"][i],
                "letter": SIZES["LETTER"][i],
                "waist_cm": 70 + (i * 6)  # Starting from 70cm, incrementing by 6cm
            })
    
    return size_mappings

def generate_products():
    """Generate 150 broeken products"""
    db = SessionLocal()
    
    try:
        # Clear existing products for test-store
        db.execute(text("DELETE FROM products WHERE store_id = 'test-store'"))
        db.commit()
        print("✅ Cleared existing products")
        
        size_mappings = generate_size_mapping()
        products_created = 0
        
        # Generate 150 products (25 types × 6 variations each)
        for i, product_type in enumerate(BROEK_TYPES[:25]):  # Take first 25 types
            for j in range(6):  # 6 variations per type
                try:
                    # Select attributes for this variation
                    color = COLORS[j % len(COLORS)]
                    fit = FITS[j % len(FITS)]
                    size_data = size_mappings[j % len(size_mappings)]
                    vendor = VENDORS[j % len(VENDORS)]
                    
                    # Generate product data
                    attributes = generate_product_attributes(product_type, color, fit, size_data)
                    tags = generate_conversational_tags(product_type, color, fit, size_data, attributes)
                    description = generate_description(product_type, color, fit, attributes)
                    
                    # Calculate price based on type and vendor
                    base_price = random.uniform(29.99, 199.99)
                    if "Premium" in product_type or vendor in ["Levi's", "Calvin Klein", "Tommy Hilfiger"]:
                        base_price *= 1.5
                    
                    # Create product
                    product_data = {
                        'store_id': 'test-store',
                        'shopify_id': f"broek_{i+1:03d}_{j+1:03d}",
                        'title': f"{vendor} {product_type} {color['name']} {fit['name']} Fit Size {size_data['letter']}",
                        'description': description,
                        'vendor': vendor,
                        'product_type': 'Pants',
                        'seo_title': f"{vendor} {product_type} {color['name']} - Size {size_data['letter']} | Broeken Store",
                        'seo_description': f"Shop {vendor} {product_type.lower()} in {color['name'].lower()} met {fit['name'].lower()} fit. Maat {size_data['letter']}. Gratis verzending vanaf €50.",
                        'product_attributes': attributes,
                        'stock_status': random.choice(['in_stock'] * 8 + ['low_stock'] * 2),  # Mostly in stock
                        'sku': f"{vendor.upper()[:3]}-{product_type.upper()[:3]}-{color['code'].upper()[:3]}-{size_data['letter']}",
                        'barcode': f"87654321{products_created+1:04d}",
                        'status': 'active',
                        'tags': tags,
                        'price': round(base_price, 2),
                        'image_url': f"https://demo-images.broeken-store.nl/{product_type.lower().replace(' ', '-')}-{color['code']}-{size_data['letter'].lower()}.jpg",
                        'created_at': datetime.now(),
                        'updated_at': datetime.now()
                    }
                    
                    # Insert product
                    insert_query = text("""
                        INSERT INTO products (
                            store_id, shopify_id, title, description, vendor, product_type,
                            seo_title, seo_description, product_attributes, stock_status,
                            sku, barcode, status, tags, price, image_url, created_at, updated_at
                        ) VALUES (
                            :store_id, :shopify_id, :title, :description, :vendor, :product_type,
                            :seo_title, :seo_description, :product_attributes, :stock_status,
                            :sku, :barcode, :status, :tags, :price, :image_url, :created_at, :updated_at
                        )
                    """)
                    
                    db.execute(insert_query, {
                        **product_data,
                        'product_attributes': json.dumps(product_data['product_attributes']),
                        'tags': json.dumps(product_data['tags'])
                    })
                    
                    products_created += 1
                    
                    if products_created % 25 == 0:
                        print(f"✅ Created {products_created} products...")
                        
                except Exception as e:
                    print(f"❌ Error creating product {products_created + 1}: {e}")
                    continue
        
        db.commit()
        print(f"\n🎉 Successfully created {products_created} broeken products!")
        
        # Show summary
        print("\n📊 SUMMARY:")
        print(f"   Total products: {products_created}")
        print(f"   Product types: {len(BROEK_TYPES[:25])}")
        print(f"   Colors: {len(COLORS)}")
        print(f"   Fits: {len(FITS)}")
        print(f"   Sizes: {len(size_mappings)}")
        print(f"   Vendors: {len(VENDORS)}")
        
        # Show sample conversational queries
        print("\n💬 SAMPLE CONVERSATIONAL QUERIES:")
        print("   - 'Broek M of 32-34 licht blauw niet te strak maar wel modern'")
        print("   - 'Toon me strakke broeken maat L in zwart'")
        print("   - 'Ik wil een broek 36-38 met stretch, casual stijl'")
        print("   - 'Hogere taille broek maat M, donker blauw'")
        print("   - 'Ruimere broeken in grijs, niet te formeel'")
        
        return products_created
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error generating products: {e}")
        return 0
    finally:
        db.close()

def verify_products():
    """Verify created products"""
    db = SessionLocal()
    
    try:
        # Count products
        result = db.execute(text("SELECT COUNT(*) FROM products WHERE store_id = 'test-store'"))
        count = result.fetchone()[0]
        print(f"\n✅ Verification: {count} products in database")
        
        # Show sample products
        result = db.execute(text("""
            SELECT title, vendor, price, 
                   product_attributes->>'size_letter' as size,
                   product_attributes->>'color' as color,
                   product_attributes->>'fit_type' as fit
            FROM products 
            WHERE store_id = 'test-store' 
            ORDER BY id LIMIT 5
        """))
        
        print("\n📋 SAMPLE PRODUCTS:")
        for row in result:
            print(f"   - {row[0]} | {row[1]} | €{row[2]} | Size {row[3]} | {row[4]} | {row[5]}")
        
        # Show tag examples
        result = db.execute(text("""
            SELECT tags
            FROM products 
            WHERE store_id = 'test-store' 
            LIMIT 1
        """))
        
        tags = result.fetchone()[0]
        print(f"\n🏷️ SAMPLE TAGS: {tags[:10]}...")  # Show first 10 tags
        
    except Exception as e:
        print(f"❌ Error verifying products: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("🚀 Starting Broeken Demo Data Generation...")
    print("=" * 60)
    
    products_count = generate_products()
    
    if products_count > 0:
        verify_products()
        print(f"\n🎯 Ready for conversational AI search testing!")
        print("   Next steps:")
        print("   1. Generate embeddings for all products")
        print("   2. Test conversational search queries")
        print("   3. Validate Shopify import functionality")
    else:
        print("❌ Failed to generate products")
