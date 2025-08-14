#!/usr/bin/env python3
"""
Convert Kaggle Fashion Product Images (Small) dataset to Findly import JSON.

Dataset reference: https://www.kaggle.com/datasets/paramaggarwal/fashion-product-images-small

Inputs (from Kaggle dataset):
- styles.csv: contains product metadata
- images/ directory: contains product images named <id>.jpg

Output:
- JSON list compatible with scripts/import_products_json.py
  Required fields: store_id, shopify_id, title
  Optional fields included: description, vendor, product_type, price, image_url, tags, status, product_attributes

Usage examples:
  python3 scripts/convert_kaggle_fashion_to_json.py \
    --styles-csv /path/to/styles.csv \
    --images-dir /path/to/images \
    --output sample_data/kaggle_fashion.json \
    --store-id fashion-kaggle \
    --copy-images  # copies images into static/kaggle_fashion and sets image_url

Then import into DB:
  python3 scripts/import_products_json.py sample_data/kaggle_fashion.json

Alternatively, fetch via KaggleHub (no manual download required):
  python3 scripts/convert_kaggle_fashion_to_json.py \
    --kaggle-dataset paramaggarwal/fashion-product-images-small \
    --output sample_data/kaggle_fashion.json \
    --store-id fashion-kaggle \
    --copy-images
"""

import argparse
import csv
import json
import os
import random
import shutil
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional

# Load environment from .env so KAGGLE_USERNAME/KAGGLE_KEY are available
try:
    from dotenv import load_dotenv  # type: ignore

    # Load default .env from CWD and ai_shopify_search/.env for consistency with the app
    load_dotenv()
    load_dotenv(os.path.join(os.path.dirname(__file__), "..", "ai_shopify_search", ".env"))
except Exception:
    pass


def try_download_kaggle_dataset(dataset_slug: str) -> Optional[str]:
    """Download a Kaggle dataset using kagglehub and return the local path.

    Returns None if kagglehub is not installed or download fails.
    """
    try:
        import kagglehub  # type: ignore

        path = kagglehub.dataset_download(dataset_slug)
        return path
    except Exception as e:
        print(f"Warning: Could not download Kaggle dataset '{dataset_slug}': {e}")
        print("Tip: pip install kagglehub")
        return None


def locate_kaggle_files(root: str) -> tuple[Optional[str], Optional[str]]:
    """Try to locate styles.csv and images directory under a downloaded dataset root.

    Returns (styles_csv_path, images_dir_path)
    """
    styles_csv: Optional[str] = None
    images_dir: Optional[str] = None

    # Common locations
    candidates_csv = [
        os.path.join(root, "styles.csv"),
        os.path.join(root, "styles", "styles.csv"),
    ]
    for p in candidates_csv:
        if os.path.exists(p):
            styles_csv = p
            break

    # Image dir may simply be "images" at root or under a subdir
    for dirpath, dirnames, _ in os.walk(root):
        for dn in dirnames:
            if dn.lower() == "images":
                images_dir = os.path.join(dirpath, dn)
                break
        if images_dir:
            break

    return styles_csv, images_dir


# Reasonable fashion price range
def synthesize_price() -> float:
    return round(random.uniform(19, 299), 2)


@dataclass
class KaggleStyle:
    id: str
    gender: Optional[str]
    master_category: Optional[str]
    sub_category: Optional[str]
    article_type: Optional[str]
    base_colour: Optional[str]
    season: Optional[str]
    year: Optional[str]
    usage: Optional[str]
    product_display_name: Optional[str]


def read_styles(csv_path: str) -> Iterable[KaggleStyle]:
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            yield KaggleStyle(
                id=str(row.get("id") or "").strip(),
                gender=(row.get("gender") or None),
                master_category=(row.get("masterCategory") or None),
                sub_category=(row.get("subCategory") or None),
                article_type=(row.get("articleType") or None),
                base_colour=(row.get("baseColour") or None),
                season=(row.get("season") or None),
                year=(row.get("year") or None),
                usage=(row.get("usage") or None),
                product_display_name=(row.get("productDisplayName") or None),
            )


def ensure_destination_dir(dest_dir: str) -> None:
    if not os.path.exists(dest_dir):
        os.makedirs(dest_dir, exist_ok=True)


def find_image(images_dir: str, style_id: str) -> Optional[str]:
    # Kaggle images are typically <id>.jpg; some datasets may include .jpeg or .png
    for ext in (".jpg", ".jpeg", ".png"):
        candidate = os.path.join(images_dir, f"{style_id}{ext}")
        if os.path.exists(candidate):
            return candidate
    return None


def copy_image_to_static(src_path: str, dest_dir: str, style_id: str) -> Optional[str]:
    try:
        ensure_destination_dir(dest_dir)
        _, ext = os.path.splitext(src_path)
        ext = ext.lower() or ".jpg"
        dest_path = os.path.join(dest_dir, f"{style_id}{ext}")
        if not os.path.exists(dest_path):
            shutil.copy2(src_path, dest_path)
        # Public URL path served by FastAPI StaticFiles (mounted at /static)
        public_url = f"/static/{os.path.basename(dest_dir)}/{style_id}{ext}"
        return public_url
    except Exception:
        return None


def build_record(
    store_id: str,
    style: KaggleStyle,
    image_url: Optional[str],
    include_price: bool = True,
) -> Dict[str, Any]:
    title = style.product_display_name or f"{style.article_type or style.sub_category or 'Product'}"

    # Construct a lightweight description from available metadata
    description_parts: List[str] = []
    if style.gender:
        description_parts.append(style.gender)
    if style.master_category:
        description_parts.append(style.master_category)
    if style.sub_category:
        description_parts.append(style.sub_category)
    if style.article_type:
        description_parts.append(style.article_type)
    if style.season:
        description_parts.append(f"season: {style.season}")
    if style.usage:
        description_parts.append(f"usage: {style.usage}")
    if style.base_colour:
        description_parts.append(f"color: {style.base_colour}")
    description = ", ".join(description_parts) if description_parts else None

    # Tags for filtering/search
    tag_candidates = [
        style.gender,
        style.master_category,
        style.sub_category,
        style.article_type,
        style.base_colour,
        style.season,
        style.usage,
    ]
    tags = [t.lower() for t in tag_candidates if t]

    product_attributes: Dict[str, Any] = {
        "gender": style.gender,
        "master_category": style.master_category,
        "sub_category": style.sub_category,
        "article_type": style.article_type,
        "base_color": style.base_colour,
        "season": style.season,
        "year": style.year,
        "usage": style.usage,
        "colors": [style.base_colour] if style.base_colour else None,
    }
    # prune empty attributes
    product_attributes = {k: v for k, v in product_attributes.items() if v not in (None, [], {})}

    record: Dict[str, Any] = {
        "store_id": store_id,
        "shopify_id": f"kaggle-{style.id}",
        "title": title,
        "description": description,
        "vendor": "Kaggle",
        "product_type": style.article_type or style.sub_category or style.master_category,
        "price": synthesize_price() if include_price else None,
        "image_url": image_url,
        "tags": tags,
        "status": "active",
        "product_attributes": product_attributes,
    }
    return record


def convert(
    styles_csv: str,
    images_dir: str,
    output_path: str,
    store_id: str,
    copy_images: bool,
    static_subdir: str,
    limit: Optional[int],
) -> int:
    if not os.path.exists(styles_csv):
        raise FileNotFoundError(styles_csv)
    if not os.path.isdir(images_dir):
        raise NotADirectoryError(images_dir)

    records: List[Dict[str, Any]] = []

    static_target_dir = os.path.join("static", static_subdir)
    if copy_images:
        ensure_destination_dir(static_target_dir)

    count = 0
    seen_ids = set()
    for style in read_styles(styles_csv):
        if not style.id or style.id in seen_ids:
            continue
        seen_ids.add(style.id)

        image_src = find_image(images_dir, style.id)
        image_url: Optional[str]
        if copy_images and image_src:
            image_url = copy_image_to_static(image_src, static_target_dir, style.id)
        else:
            # If not copying, keep None or point directly to local file path (not ideal for web)
            image_url = None

        rec = build_record(store_id=store_id, style=style, image_url=image_url, include_price=True)
        records.append(rec)
        count += 1

        if limit is not None and count >= limit:
            break

    # Write output JSON
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

    return len(records)


def main():
    parser = argparse.ArgumentParser(description="Convert Kaggle fashion dataset to Findly JSON")
    parser.add_argument("--styles-csv", required=False, help="Path to Kaggle styles.csv")
    parser.add_argument("--images-dir", required=False, help="Directory with product images (<id>.jpg)")
    parser.add_argument("--output", default="sample_data/kaggle_fashion.json", help="Output JSON path")
    parser.add_argument("--store-id", default="fashion-kaggle", help="Target store_id to set on records")
    parser.add_argument("--copy-images", action="store_true", help="Copy images into static/kaggle_fashion (or custom subdir)")
    parser.add_argument("--static-subdir", default="kaggle_fashion", help="Subdirectory under static/ to copy images")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of records (for quick tests)")
    parser.add_argument("--kaggle-dataset", default=None, help="Kaggle dataset slug to auto-download via kagglehub (e.g. 'paramaggarwal/fashion-product-images-small')")

    args = parser.parse_args()

    styles_csv = args.styles_csv
    images_dir = args.images_dir

    if args.kaggle_dataset:
        dl_path = try_download_kaggle_dataset(args.kaggle_dataset)
        if not dl_path:
            raise SystemExit(1)
        kc, ki = locate_kaggle_files(dl_path)
        if kc:
            styles_csv = styles_csv or kc
        if ki:
            images_dir = images_dir or ki

    if not styles_csv or not images_dir:
        parser.error("--styles-csv and --images-dir are required unless --kaggle-dataset is provided and auto-detected")

    total = convert(
        styles_csv=styles_csv,
        images_dir=images_dir,
        output_path=args.output,
        store_id=args.store_id,
        copy_images=args.copy_images,
        static_subdir=args.static_subdir,
        limit=args.limit,
    )
    print(f"Wrote {total} products to {args.output}")
    if args.copy_images:
        print(f"Images available under /static/{args.static_subdir}/... (served by FastAPI)")


if __name__ == "__main__":
    main()


