#!/usr/bin/env python3
"""
Evaluate search quality for a suite of queries against the live API.

Metrics:
- Precision@3, Precision@5
- MRR@5
- Cosine similarity between query embedding and top-K product vectors

Usage:
  python3 scripts/evaluate_search_quality.py \
    --suite sample_data/kaggle_eval_queries.json \
    --store fashion-kaggle \
    --limit 10 \
    --out reports/kaggle_eval.csv
"""

import argparse
import csv
import json
import math
import os
import sys
import time
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional, Tuple, Union

import httpx

# Ensure project root on path to access DB and embeddings
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from ai_shopify_search.core.database import SessionLocal
from ai_shopify_search.core.models import Product
from ai_shopify_search.core.embeddings import generate_embedding


def cosine_similarity(a: List[float], b: List[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def precision_at_k(expected: Union[str, List[str]], items: List[Dict[str, Any]], k: int) -> float:
    # Support multiple acceptable expected types
    if isinstance(expected, list):
        expected_l = [e.lower() for e in expected if e]
    else:
        expected_l = [(expected or "").lower()] if expected else []
    if not expected_l:
        return 0.0
    hits = 0
    for it in items[:k]:
        pt = (it.get("product_type") or "").lower()
        if any(e in pt for e in expected_l):
            hits += 1
    return hits / max(1, min(k, len(items)))


def mrr_at_k(expected: Union[str, List[str]], items: List[Dict[str, Any]], k: int) -> float:
    if isinstance(expected, list):
        expected_l = [e.lower() for e in expected if e]
    else:
        expected_l = [(expected or "").lower()] if expected else []
    if not expected_l:
        return 0.0
    for idx, it in enumerate(items[:k], start=1):
        pt = (it.get("product_type") or "").lower()
        if any(e in pt for e in expected_l):
            return 1.0 / idx
    return 0.0


def average_query_similarity(query: str, product_ids: List[int], db) -> float:
    if not product_ids:
        return 0.0
    # Get query embedding using the same provider as the app
    qvec = generate_embedding(title=query, use_case="query")
    if not isinstance(qvec, list):
        return 0.0
    # Fetch product vectors
    vecs: List[List[float]] = []
    for pid in product_ids:
        p = db.get(Product, pid)
        v = getattr(p, "combined_embedding_vector", None) if p else None
        if v is None:
            continue
        try:
            # Accept list, tuple, pgvector vector, numpy array, memoryview
            if isinstance(v, list):
                vec = v
            elif isinstance(v, tuple):
                vec = list(v)
            elif isinstance(v, (bytes, bytearray, memoryview)):
                vec = list(v)  # may not occur, fallback
            else:
                # Attempt generic iterable conversion
                vec = list(v)
            if vec:
                # Ensure floats
                vecs.append([float(x) for x in vec])
        except Exception:
            continue
    if not vecs:
        return 0.0
    sims = [cosine_similarity(qvec, v) for v in vecs]
    return sum(sims) / len(sims)


@dataclass
class EvalRow:
    query: str
    expected_type: str  # canonical string for reporting
    p_at_3: float
    p_at_5: float
    mrr_5: float
    cos_avg_top5: float
    result_count: int
    latency_ms: float
def infer_expected_types(query: str, provided: str) -> Tuple[str, List[str]]:
    """Return (canonical_expected, acceptable_expected_list).

    - If provided is present, normalize common NL synonyms to Kaggle types.
    - Else, infer from query terms.
    """
    q = (query or "").lower()
    p = (provided or "").lower()

    def has(*terms: str) -> bool:
        return any(t in q or t in p for t in terms)

    candidates: List[str] = []

    # Tops/Shirts/Tshirts
    if has("tshirt", "t-shirt", "t shirt"):
        candidates.append("Tshirts")
    if has("shirt", "overhemd"):
        candidates.append("Shirts")

    # Dresses
    if has("jurk", "dress"):
        candidates.append("Dress")

    # Bottoms
    if has("jeans", "spijkerbroek"):
        candidates.append("Jeans")
    if has("broek", "pants", "trouser"):
        # Prefer Jeans if explicitly present, else Track Pants as fallback for generic broek
        if "Jeans" not in candidates:
            candidates.append("Track Pants")
    if has("shorts", "korte broek"):
        candidates.append("Shorts")

    # Shoes
    if has("sneaker", "sneakers", "schoenen", "shoe"):
        if has("sport", "running", "hardloop"):
            candidates.append("Sports Shoes")
        candidates.append("Casual Shoes")
    if has("sandalen", "sandal"):
        candidates.append("Sandals")
    if has("slippers", "flipflops", "flip flops"):
        candidates.append("Flip Flops")
    if has("hakken", "heels"):
        candidates.append("Heels")

    # Accessories
    if has("horloge", "watch"):
        candidates.append("Watches")
    if has("handtas", "tas", "handbag"):
        candidates.append("Handbags")
    if has("zonnebril", "bril", "sunglass"):
        candidates.append("Sunglasses")

    # Intimates
    if has("bh", "bra"):
        candidates.append("Bra")

    # Generic Tops
    if has("top"):
        candidates.append("Tops")

    # If provided is explicit and not matched above, use it as-is
    if provided and not candidates:
        candidates = [provided.strip()]

    # Deduplicate preserving order
    seen = set()
    uniq = []
    for c in candidates:
        if c and c not in seen:
            seen.add(c)
            uniq.append(c)

    canonical = uniq[0] if uniq else (provided or "")
    return canonical, uniq



def _load_query_items(suite_path: str, store_id: str) -> List[Dict[str, Any]]:
    """Load queries from various suite formats.

    Supported formats:
    - ["query1", "query2", ...]
    - [{"query": "...", "expected_type": "..."}, ...]
    - {"suites": [{"store_id": "...", "queries": [ ... strings or dicts ... ]}, ...]}
    - {"queries": [ ... ]}
    """
    data = json.load(open(suite_path, "r", encoding="utf-8"))

    # If top-level has suites, pick matching store
    if isinstance(data, dict) and "suites" in data:
        for s in data.get("suites", []):
            if s.get("store_id") == store_id:
                q = s.get("queries", [])
                # Normalize to dicts
                items: List[Dict[str, Any]] = []
                for it in q:
                    if isinstance(it, str):
                        items.append({"query": it})
                    elif isinstance(it, dict):
                        items.append(it)
                return items
        return []

    # If top-level has queries array
    if isinstance(data, dict) and "queries" in data:
        q = data.get("queries", [])
        items: List[Dict[str, Any]] = []
        for it in q:
            if isinstance(it, str):
                items.append({"query": it})
            elif isinstance(it, dict):
                items.append(it)
        return items

    # If pure list
    if isinstance(data, list):
        items: List[Dict[str, Any]] = []
        for it in data:
            if isinstance(it, str):
                items.append({"query": it})
            elif isinstance(it, dict):
                items.append(it)
        return items

    return []


def evaluate_suite(
    suite_path: str, store_id: str, limit: int, base_url: str, out_csv: Optional[str]
) -> Tuple[List[EvalRow], Dict[str, float]]:
    raw_items: List[Dict[str, Any]] = _load_query_items(suite_path, store_id)

    client = httpx.Client(timeout=60.0)
    db = SessionLocal()
    rows: List[EvalRow] = []

    try:
        for item in raw_items:
            if isinstance(item, dict):
                stack_list = item.get("stack") or item.get("stacked_prompts")
                query = item.get("query") or (" ".join(stack_list) if stack_list else "")
                provided_expected = item.get("expected_type") or item.get("expected") or ""
                canonical_expected, expected_list = infer_expected_types(query, provided_expected)
                stack = stack_list or None
            else:
                query = str(item)
                provided_expected = ""
                canonical_expected, expected_list = infer_expected_types(query, provided_expected)
                stack = None

            payload = {
                "query": query,
                "limit": limit,
                "store_id": store_id,
            }
            if stack:
                payload["stacked_prompts"] = stack

            t0 = time.time()
            resp = client.post(f"{base_url}/api/products/search", json=payload)
            latency = (time.time() - t0) * 1000
            if resp.status_code != 200:
                rows.append(
                    EvalRow(
                        query=query,
                        expected_type=canonical_expected,
                        p_at_3=0.0,
                        p_at_5=0.0,
                        mrr_5=0.0,
                        cos_avg_top5=0.0,
                        result_count=0,
                        latency_ms=latency,
                    )
                )
                continue

            body = resp.json()
            results = body.get("results", [])

            p3 = precision_at_k(expected_list, results, 3) if expected_list else 0.0
            p5 = precision_at_k(expected_list, results, 5) if expected_list else 0.0
            mrr5 = mrr_at_k(expected_list, results, 5) if expected_list else 0.0
            ids = [r.get("id") for r in results[:5] if isinstance(r.get("id"), int)]
            cos_avg = average_query_similarity(query, ids, db)

            rows.append(
                EvalRow(
                    query=query,
                    expected_type=canonical_expected,
                    p_at_3=p3,
                    p_at_5=p5,
                    mrr_5=mrr5,
                    cos_avg_top5=cos_avg,
                    result_count=len(results),
                    latency_ms=latency,
                )
            )

    finally:
        db.close()
        client.close()

    # Aggregate
    agg = {
        "avg_p_at_3": sum(r.p_at_3 for r in rows) / max(1, len(rows)),
        "avg_p_at_5": sum(r.p_at_5 for r in rows) / max(1, len(rows)),
        "avg_mrr_5": sum(r.mrr_5 for r in rows) / max(1, len(rows)),
        "avg_cos": sum(r.cos_avg_top5 for r in rows) / max(1, len(rows)),
        "avg_latency_ms": sum(r.latency_ms for r in rows) / max(1, len(rows)),
    }

    # Output CSV
    if out_csv:
        os.makedirs(os.path.dirname(out_csv), exist_ok=True)
        with open(out_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow([
                "query",
                "expected_type",
                "precision@3",
                "precision@5",
                "mrr@5",
                "cosine_avg_top5",
                "result_count",
                "latency_ms",
            ])
            for r in rows:
                w.writerow([
                    r.query,
                    r.expected_type,
                    f"{r.p_at_3:.3f}",
                    f"{r.p_at_5:.3f}",
                    f"{r.mrr_5:.3f}",
                    f"{r.cos_avg_top5:.3f}",
                    r.result_count,
                    f"{r.latency_ms:.0f}",
                ])

    return rows, agg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", required=True)
    ap.add_argument("--store", required=True)
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--base-url", default="http://127.0.0.1:8000")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    rows, agg = evaluate_suite(args.suite, args.store, args.limit, args.base_url, args.out)

    # Print concise summary
    print(
        json.dumps(
            {
                "total": len(rows),
                "avg_p@3": round(agg["avg_p_at_3"], 3),
                "avg_p@5": round(agg["avg_p_at_5"], 3),
                "avg_mrr@5": round(agg["avg_mrr_5"], 3),
                "avg_cos": round(agg["avg_cos"], 3),
                "avg_latency_ms": round(agg["avg_latency_ms"], 0),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()


