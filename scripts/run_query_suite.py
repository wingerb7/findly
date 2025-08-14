#!/usr/bin/env python3
"""
Run query suites against the live API with prompt stacking and compute simple relevance heuristics.

Usage:
  python3 scripts/run_query_suite.py --suite sample_data/query_suites_kaggle.json --limit 10
"""

import argparse
import json
import re
import time
from typing import Any, Dict, List

import httpx


COLOR_MAP = {
    "blauw": "blue",
    "zwart": "black",
    "wit": "white",
    "rood": "red",
    "groen": "green",
    "grijs": "grey",
    "bruin": "brown",
    "zilver": "silver",
}


def clean_token(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").strip().lower())


def expected_tokens(stack: List[str]) -> List[str]:
    toks: List[str] = []
    for part in stack:
        p = clean_token(part)
        toks.append(p)
        if p in COLOR_MAP:
            toks.append(COLOR_MAP[p])
        # basic synonyms
        if p in ("tshirt", "t-shirt", "shirt"):
            toks.extend(["tshirt", "t-shirt", "shirt", "tops"])
        if p in ("sneakers", "schoenen"):
            toks.extend(["shoe", "shoes", "sneaker", "sneakers"])
        if p in ("jurk", "dress"):
            toks.extend(["dress", "jurk"])
        if p in ("goedkoop", "budget", "cheap"):
            toks.extend(["cheap", "budget"])
    # de-dup
    out: List[str] = []
    seen = set()
    for t in toks:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out


def score_item(item: Dict[str, Any], exp: List[str]) -> float:
    title = clean_token(item.get("title"))
    vendor = clean_token(item.get("vendor"))
    ptype = clean_token(item.get("product_type"))
    tags = [clean_token(t) for t in (item.get("tags") or [])]
    pa = item.get("product_attributes") or {}
    colors = [clean_token(c) for c in (pa.get("colors") or [])]
    gender = clean_token(pa.get("gender"))

    s = 0.0
    for t in exp:
        if t and (t in title or t in vendor or t in ptype or t in tags or t in colors or t == gender):
            s += 1.0
    # light price heuristic for budget/goedkoop
    if any(t in ("cheap", "budget", "goedkoop") for t in exp):
        price = item.get("price")
        if isinstance(price, (int, float)) and price is not None:
            s += max(0.0, 3.0 - (price / 100.0))  # reward lower prices
    return s


def run_suite(suite_path: str, limit: int = 10, base_url: str = "http://127.0.0.1:8000") -> None:
    data = json.load(open(suite_path, "r", encoding="utf-8"))
    suites = data.get("suites", [])
    client = httpx.Client(timeout=60.0)

    for s in suites:
        store_id = s.get("store_id")
        queries = s.get("queries", [])
        print(f"\n=== Store: {store_id} | {len(queries)} stacks ===")
        for q in queries:
            stack = q.get("stack") if isinstance(q, dict) else [q]
            payload = {
                "query": " ".join(stack),
                "limit": limit,
                "store_id": store_id,
                "stacked_prompts": stack,
            }
            t0 = time.time()
            resp = client.post(f"{base_url}/api/products/search", json=payload)
            dt = (time.time() - t0) * 1000
            if resp.status_code != 200:
                print(f"- {' + '.join(stack)} | HTTP {resp.status_code}")
                continue
            body = resp.json()
            items = body.get("results", [])
            exp = expected_tokens(stack)
            scored = [(score_item(it, exp), it) for it in items]
            scored.sort(key=lambda x: x[0], reverse=True)
            top5 = scored[:5]
            avg_score = sum(s for s, _ in top5) / max(1, len(top5))
            print(f"- {' + '.join(stack)} | {len(items)} results | {dt:.0f}ms | avg_score_top5={avg_score:.2f}")
            for i, (sco, it) in enumerate(top5, 1):
                price = it.get("price")
                print(f"  {i}. {it.get('title')} | {it.get('vendor')} | €{price} | score={sco:.1f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", required=True)
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--base-url", default="http://127.0.0.1:8000")
    args = ap.parse_args()
    run_suite(args.suite, args.limit, args.base_url)


if __name__ == "__main__":
    main()


