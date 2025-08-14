#!/usr/bin/env python3
"""
Generate fake image-derived insights for products (caption, style, keywords, colors, vibe)
and persist them into product_attributes.image_insights. Then re-embed products so
semantic search benefits immediately.

Usage examples:
  python3 scripts/generate_fake_image_insights.py --stores fashion-hq home-shop --limit 500
  python3 scripts/generate_fake_image_insights.py --all --limit 1000

Notes:
  - This is a heuristic faker to simulate vision metadata. Replace later with real vision output.
  - Writes into product_attributes.image_insights; schema remains JSON.
"""

import argparse
import json
import logging
import os
import random
import re
import sys
from typing import Any, Dict, List, Optional


# Ensure we can import the app modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "ai_shopify_search")))

from ai_shopify_search.core.database import get_db
from ai_shopify_search.core.models import Product
from ai_shopify_search.utils.embedding_utils import EmbeddingUtils


logger = logging.getLogger("fake_image_insights")
logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s:%(message)s")


COLOR_WORDS = {
    "rood": ["rood", "red"],
    "blauw": ["blauw", "blue"],
    "groen": ["groen", "green"],
    "zwart": ["zwart", "black"],
    "wit": ["wit", "white"],
    "grijs": ["grijs", "gray", "grey"],
    "geel": ["geel", "yellow"],
    "bruin": ["bruin", "brown"],
    "paars": ["paars", "purple"],
    "oranje": ["oranje", "orange"],
    "natuurlijk": ["natuurlijk", "natural", "hout", "eiken", "oak"],
}

STYLE_WORDS = {
    "industrieel": ["industrieel", "industrial"],
    "scandinavisch": ["scandinavisch", "scandi", "scandinavian"],
    "minimalistisch": ["minimalistisch", "minimal", "minimalist"],
    "modern": ["modern", "contemporary"],
    "klassiek": ["klassiek", "classic"],
    "boho": ["boho", "bohemian"],
    "feestelijk": ["feestelijk", "party", "evening", "gala"],
    "chic": ["chic", "elegant"],
}

VIBE_WORDS = ["elegant", "chic", "warm", "casual", "sportief", "modern", "rustig"]


def detect_terms(text: str, mapping: Dict[str, List[str]]) -> List[str]:
    if not text:
        return []
    t = text.lower()
    found = []
    for key, words in mapping.items():
        if any(re.search(rf"\b{re.escape(w)}\b", t) for w in words):
            found.append(key)
    return list(dict.fromkeys(found))


def list_from_attrs(attrs: Dict[str, Any], key: str) -> List[str]:
    v = attrs.get(key)
    if isinstance(v, list):
        return [str(x) for x in v]
    if isinstance(v, str):
        return [v]
    return []


def build_caption(title: str, colors: List[str], style: List[str], product_type: Optional[str]) -> str:
    color_txt = colors[0] if colors else ""
    style_txt = style[0] if style else ""
    noun = product_type or "product"
    bits = []
    if color_txt:
        bits.append(color_txt)
    bits.append(noun)
    if style_txt:
        return f"{style_txt.capitalize()} {' '.join(bits)}"
    return " ".join(bit for bit in ["Charmante", " ".join(bits)] if bit).strip()


def fake_insights_for_product(p: Product) -> Dict[str, Any]:
    title = (p.title or "").strip()
    desc = (p.description or "").strip()
    vendor = (p.vendor or "").strip()
    ptype = (p.product_type or "").strip().lower()

    attrs: Dict[str, Any] = (p.product_attributes or {}) if isinstance(p.product_attributes, dict) else {}

    # Seed with existing color/materials if present
    colors = set(list_from_attrs(attrs, "colors"))
    materials = set(list_from_attrs(attrs, "materials"))

    # Heuristic detection from text
    base_text = " | ".join(x for x in [title, desc, vendor, ptype] if x)
    colors |= set(detect_terms(base_text, COLOR_WORDS))
    style = detect_terms(base_text, STYLE_WORDS)

    # Defaults if nothing detected
    if not colors:
        colors.add(random.choice(["zwart", "wit", "natuurlijk", "blauw"]))
    if not style:
        style = [random.choice(list(STYLE_WORDS.keys()))]

    # Vibe and keywords
    vibe = random.choice(VIBE_WORDS)
    keywords = list(set(style + list(colors)))

    caption = build_caption(title, list(colors), style, p.product_type)

    insights = {
        "caption": caption,
        "keywords": keywords,
        "style": style,
        "colors": list(colors),
        "materials": list(materials) if materials else None,
        "vibe": vibe,
        "confidence": round(random.uniform(0.65, 0.9), 2),
    }

    # Remove Nones
    insights = {k: v for k, v in insights.items() if v is not None}
    return insights


def process(db, stores: Optional[List[str]], limit: Optional[int], dry_run: bool) -> int:
    q = db.query(Product)
    if stores:
        q = q.filter(Product.store_id.in_(stores))
    if limit and limit > 0:
        q = q.limit(limit)
    products = q.all()
    if not products:
        logger.info("No products found for selection")
        return 0

    emb = EmbeddingUtils()
    updated = 0
    for p in products:
        try:
            attrs = (p.product_attributes or {}) if isinstance(p.product_attributes, dict) else {}
            insights = fake_insights_for_product(p)
            attrs["image_insights"] = insights
            if not dry_run:
                p.product_attributes = attrs
                db.add(p)
                db.commit()
                # re-embed with new attributes
                emb.ensure_product_embedding(db, p, force=True)
            updated += 1
        except Exception as e:
            logger.error(f"Failed to update product id={getattr(p,'id',None)}: {e}")
            db.rollback()
    return updated


def main():
    parser = argparse.ArgumentParser(description="Generate fake image insights for products")
    parser.add_argument("--stores", nargs="*", help="Store IDs to include")
    parser.add_argument("--all", action="store_true", help="Process all stores")
    parser.add_argument("--limit", type=int, default=0, help="Limit number of products")
    parser.add_argument("--dry-run", action="store_true", help="Do not persist changes")
    args = parser.parse_args()

    stores = None if args.all else (args.stores or None)
    db = next(get_db())
    try:
        count = process(db, stores, args.limit, args.dry_run)
        if args.dry_run:
            logger.info(f"[DRY RUN] Would update {count} products")
        else:
            logger.info(f"Updated {count} products with image_insights and re-embedded")
    finally:
        db.close()


if __name__ == "__main__":
    main()


