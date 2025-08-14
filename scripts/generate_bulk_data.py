#!/usr/bin/env python3
"""
Generate synthetic bulk products with rich attributes for multiple stores.

Usage:
  python3 scripts/generate_bulk_data.py --count 300 --output sample_data/generated_products_300.json

Notes:
- Creates realistic `product_attributes.dimensions` and `product_attributes.specs` when relevant
- Required fields included: store_id, shopify_id, title
- Stores are created by the importer if they don't exist
"""

import argparse
import json
import random
from typing import Any, Dict, List

STORES = [
    ("home-shop", ["CasaNova", "Interieur Haven", "NordicHome"]),
    ("tech-hub", ["BrandX", "BrandY", "MegaTech"]),
    ("fashion-hq", ["UrbanFeet", "BlueDenim", "Moda"]),
    ("decor-house", ["Decora", "Atelier", "Wood&Steel"]),
    ("gadget-store", ["Gizmo", "Electra", "NanoWorks"]),
]

INTERIOR_TYPES = ["Tafel", "Bureau", "Kast", "Salontafel", "Stoel"]
TECH_TYPES = ["Laptop", "Desktop", "Monitor"]
FASHION_TYPES = ["Schoenen", "Broek", "Shirt"]

COLORS = ["zwart", "wit", "grijs", "blauw", "groen", "rood", "natuurlijk"]
MATERIALS = ["hout", "metaal", "katoen", "polyester", "leer", "mesh", "rubber", "eiken"]
SIZES_FASHION = [["S", "M", "L", "XL"], ["38", "39", "40", "41", "42", "43", "44"], []]

CPUS = ["Intel i5", "Intel i7", "AMD Ryzen 5", "AMD Ryzen 7"]
RAMS = ["8GB", "16GB", "32GB"]
STORAGES = ["256GB SSD", "512GB SSD", "1TB SSD"]
GPUS = ["RTX 3050", "RTX 4050", "RX 6600", None]
MONITOR_SIZES = ["24 inch", "27 inch", "32 inch"]
REFRESH = ["60hz", "75hz", "144hz"]


def rand_price(category: str) -> float:
    if category == "interior":
        return round(random.uniform(49, 1499), 2)
    if category == "tech":
        return round(random.uniform(299, 2499), 2)
    if category == "fashion":
        return round(random.uniform(19, 299), 2)
    return round(random.uniform(10, 999), 2)


def make_dimensions(ptype: str) -> Dict[str, Any]:
    if ptype in ("Tafel", "Bureau", "Kast"):
        return {
            "length": f"{random.randint(80, 220)} cm",
            "width": f"{random.randint(40, 120)} cm",
            "height": f"{random.randint(40, 220)} cm",
        }
    if ptype in ("Salontafel",):
        return {
            "diameter": f"{random.randint(60, 110)} cm",
            "height": f"{random.randint(30, 50)} cm",
        }
    if ptype in ("Monitor",):
        return {
            "size": random.choice(MONITOR_SIZES),
        }
    return {}


def make_specs(ptype: str) -> Dict[str, Any]:
    if ptype in ("Laptop", "Desktop"):
        gpu = random.choice(GPUS)
        specs = {
            "cpu": random.choice(CPUS),
            "ram": random.choice(RAMS),
            "storage": random.choice(STORAGES),
        }
        if gpu:
            specs["gpu"] = gpu
        return specs
    if ptype == "Monitor":
        return {
            "refresh": random.choice(REFRESH),
            "panel": random.choice(["IPS", "VA", "TN"]),
        }
    return {}


def make_title(ptype: str, vendor: str) -> str:
    if ptype in ("Laptop", "Desktop"):
        return f"{ptype} {random.choice(['Pro', 'Air', 'X', 'Plus'])} {random.choice(['14', '15', '16'])}"
    if ptype == "Monitor":
        return f"{ptype} {random.choice(['24', '27', '32'])} inch {random.choice(['IPS', 'VA'])}"
    if ptype in ("Tafel", "Bureau", "Kast", "Salontafel"):
        base = random.choice(["Eiken", "Hout", "Industrieel", "Scandinavisch"]) 
        return f"{ptype} {base}"
    if ptype in ("Schoenen", "Broek", "Shirt"):
        return f"{ptype} {random.choice(['Slim', 'Classic', 'Runner', 'Basic'])}"
    return f"{ptype} {vendor}"


def synthesize_products(count: int) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    for i in range(count):
        store_id, vendors = random.choice(STORES)
        vendor = random.choice(vendors)

        # decide category by store bias
        if store_id in ("home-shop", "decor-house"):
            ptype = random.choice(INTERIOR_TYPES)
            category = "interior"
        elif store_id in ("tech-hub", "gadget-store"):
            ptype = random.choice(TECH_TYPES)
            category = "tech"
        else:
            ptype = random.choice(FASHION_TYPES)
            category = "fashion"

        title = make_title(ptype, vendor)
        price = rand_price(category)
        dims = make_dimensions(ptype)
        specs = make_specs(ptype)
        sizes = random.choice(SIZES_FASHION) if ptype in ("Schoenen", "Broek", "Shirt") else []

        rec: Dict[str, Any] = {
            "store_id": store_id,
            "shopify_id": f"gen-{store_id}-{i+1}",
            "title": title,
            "description": f"{ptype} van {vendor} met hoogwaardige afwerking.",
            "vendor": vendor,
            "product_type": ptype,
            "price": price,
            "image_url": None,
            "tags": [ptype.lower(), vendor.lower()],
            "status": "active",
            "product_attributes": {
                "dimensions": dims if dims else None,
                "specs": specs if specs else None,
                "sizes": sizes if sizes else None,
                "colors": random.sample(COLORS, k=random.randint(0, 2)),
                "materials": random.sample(MATERIALS, k=random.randint(0, 2)),
            },
        }
        # prune empty dict entries
        pa = rec["product_attributes"]
        rec["product_attributes"] = {k: v for k, v in pa.items() if v}
        records.append(rec)
    return records


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=300)
    parser.add_argument("--output", type=str, required=True)
    args = parser.parse_args()

    data = synthesize_products(args.count)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Wrote {len(data)} products to {args.output}")


if __name__ == "__main__":
    main()


