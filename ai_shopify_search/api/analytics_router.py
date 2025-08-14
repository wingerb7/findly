#!/usr/bin/env python3
"""
Analytics Router

Provides summary analytics across searches overall and per store.
"""

import logging
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ai_shopify_search.core.database import get_db
from ai_shopify_search.core.models import SearchAnalytics, PopularSearch

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


def _within_days(ts: Optional[datetime], days: int) -> bool:
    if not ts:
        return False
    return ts >= datetime.utcnow() - timedelta(days=days)


def _summarize(records: list[SearchAnalytics]) -> Dict[str, Any]:
    total = len(records)
    if total == 0:
        return {
            "total_searches": 0,
            "avg_response_time_ms": 0.0,
            "avg_results_count": 0.0,
            "top_queries": [],
            "store_usage": {},
            "daily_counts": {},
        }

    response_times: list[float] = []
    results_counts: list[int] = []
    query_counter: Counter[str] = Counter()
    store_counter: Counter[str] = Counter()
    daily_counts: defaultdict[str, int] = defaultdict(int)

    for rec in records:
        # Response time
        rt = getattr(rec, "response_time_ms", None)
        if isinstance(rt, (int, float)):
            response_times.append(float(rt))

        # Result count
        rc = getattr(rec, "result_count", None)
        if isinstance(rc, (int, float)):
            try:
                results_counts.append(int(rc))
            except Exception:
                pass

        # Query counter
        q = getattr(rec, "query", None)
        if isinstance(q, str) and q.strip():
            query_counter[q] += 1

        # Store usage (from filters)
        flt = getattr(rec, "filters", None)
        if isinstance(flt, dict):
            sid = flt.get("store_id") or flt.get("storeId")
            if sid:
                store_counter[str(sid)] += 1

        # Daily counts
        ts = getattr(rec, "timestamp", None)
        if isinstance(ts, datetime):
            day = ts.strftime("%Y-%m-%d")
            daily_counts[day] += 1

    def _avg(vals: list[float]) -> float:
        return float(sum(vals) / len(vals)) if vals else 0.0

    return {
        "total_searches": total,
        "avg_response_time_ms": round(_avg(response_times), 2),
        "avg_results_count": round(_avg(results_counts), 2),
        "top_queries": [
            {"query": q, "count": c} for q, c in query_counter.most_common(10)
        ],
        "store_usage": dict(store_counter),
        "daily_counts": dict(daily_counts),
    }


@router.get("/summary")
async def analytics_summary(
    days: int = Query(30, ge=1, le=365, description="How many days to include"),
    db: Session = Depends(get_db),
):
    """Overall analytics summary over the last N days."""
    try:
        records = db.query(SearchAnalytics).all()
        recent = [r for r in records if _within_days(getattr(r, "timestamp", None), days)]
        return _summarize(recent)
    except Exception as e:
        logger.error(f"Analytics summary failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/summary/store/{store_id}")
async def analytics_summary_store(
    store_id: str,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
):
    """Per-store analytics summary based on stored filters."""
    try:
        records = db.query(SearchAnalytics).all()
        recent = [r for r in records if _within_days(getattr(r, "timestamp", None), days)]
        filtered: list[SearchAnalytics] = []
        for r in recent:
            try:
                flt = r.filters if isinstance(r.filters, dict) else None
                if flt and str(flt.get("store_id")) == store_id:
                    filtered.append(r)
            except Exception:
                continue
        return _summarize(filtered)
    except Exception as e:
        logger.error(f"Analytics store summary failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/debug")
async def analytics_debug(
    limit: int = Query(10, ge=1, le=100),
    store_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Return basic debug info from SearchAnalytics to verify writes."""
    try:
        q = db.query(SearchAnalytics).order_by(SearchAnalytics.id.desc())
        rows = q.limit(limit).all()
        total = db.query(SearchAnalytics).count()

        def _row(r: SearchAnalytics):
            return {
                "id": r.id,
                "query": r.query,
                "result_count": getattr(r, "result_count", None),
                "page": r.page,
                "limit": r.limit,
                "response_time_ms": r.response_time_ms,
                "search_type": r.search_type,
                "filters": r.filters,
                "timestamp": r.timestamp.isoformat() if getattr(r, "timestamp", None) else None,
            }

        if store_id:
            rows = [
                r
                for r in rows
                if isinstance(r.filters, dict) and str(r.filters.get("store_id")) == store_id
            ]

        return {"total": total, "sample": [_row(r) for r in rows]}
    except Exception as e:
        logger.error(f"Analytics debug failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))



@router.get("/suggestions")
async def analytics_suggestions(
    store_id: str | None = Query(None),
    limit: int = Query(5, ge=1, le=20),
    current: str | None = Query(None, description="Comma-separated current stacked prompts to exclude"),
    db: Session = Depends(get_db),
):
    """Return up to N suggestion strings for a store based on recent analytics.

    Sources (in order):
    1) tokens from filters.stacked_prompts (recent rows)
    2) recent queries for the store
    3) PopularSearch fallback
    """
    try:
        exclude_tokens = set(
            t.strip().lower() for t in (current.split(",") if current else []) if t.strip()
        )

        # Scan recent analytics (bounded) for performance
        recent_rows = (
            db.query(SearchAnalytics)
            .order_by(SearchAnalytics.id.desc())
            .limit(1000)
            .all()
        )

        token_counter: Counter[str] = Counter()
        query_counter: Counter[str] = Counter()

        for r in recent_rows:
            flt = r.filters if isinstance(r.filters, dict) else None
            sid = None
            if flt and isinstance(flt, dict):
                sid = flt.get("store_id") or flt.get("storeId")
            if store_id and sid and str(sid) != str(store_id):
                continue

            if isinstance(r.query, str) and r.query.strip():
                query_counter[r.query.strip()] += 1

            if flt and isinstance(flt, dict):
                sp = flt.get("stacked_prompts") or flt.get("stack") or []
                if isinstance(sp, list):
                    for t in sp:
                        if isinstance(t, str) and t.strip():
                            token = t.strip().lower()
                            if token and token not in exclude_tokens:
                                token_counter[token] += 1

        # Compose candidates with simple scoring
        candidates: dict[str, float] = {}
        for tok, cnt in token_counter.items():
            candidates[tok] = candidates.get(tok, 0.0) + 1.0 * cnt
        for q, cnt in query_counter.items():
            qn = q.lower()
            if qn not in exclude_tokens:
                candidates[qn] = candidates.get(qn, 0.0) + 0.5 * cnt

        # Fallback to PopularSearch if needed
        if len(candidates) < limit:
            popular_rows = (
                db.query(PopularSearch)
                .order_by(PopularSearch.search_count.desc())
                .limit(limit * 3)
                .all()
            )
            for row in popular_rows:
                qn = (row.query or "").strip().lower()
                if not qn or qn in exclude_tokens:
                    continue
                candidates[qn] = candidates.get(qn, 0.0) + 0.25 * (row.search_count or 1)

        # Rank and format
        ranked = sorted(candidates.items(), key=lambda kv: kv[1], reverse=True)
        suggestions = []
        seen = set()
        for text, _score in ranked:
            if text in seen:
                continue
            seen.add(text)
            suggestions.append(text)
            if len(suggestions) >= limit:
                break

        return {"store_id": store_id, "limit": limit, "suggestions": suggestions}

    except Exception as e:
        logger.error(f"Analytics suggestions failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/prompt_patterns")
async def analytics_prompt_patterns(
    store_id: Optional[str] = Query(None),
    days: int = Query(30, ge=1, le=365),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Aggregate stacked prompt usage and common transitions for the dashboard."""
    try:
        cutoff = datetime.utcnow() - timedelta(days=days)
        q = db.query(SearchAnalytics)
        # Rough bound for performance; most recent first
        rows = (
            q.order_by(SearchAnalytics.id.desc())
            .limit(5000)
            .all()
        )

        token_counter: Counter[str] = Counter()
        pair_counter: Counter[str] = Counter()
        stack_counter: Counter[str] = Counter()

        def _norm(s: str) -> str:
            return (s or "").strip().lower()

        for r in rows:
            ts = getattr(r, "timestamp", None)
            if isinstance(ts, datetime) and ts < cutoff:
                continue
            flt = r.filters if isinstance(r.filters, dict) else None
            sid = None
            if flt:
                sid = flt.get("store_id") or flt.get("storeId")
            if store_id and sid and str(sid) != str(store_id):
                continue

            sp = []
            if flt and isinstance(flt.get("stacked_prompts"), list):
                sp = [_norm(x) for x in flt.get("stacked_prompts") if isinstance(x, str) and x.strip()]
            if not sp:
                # Try to infer from query by splitting; conservative
                qtext = _norm(getattr(r, "query", ""))
                if qtext:
                    sp = [qtext]

            if not sp:
                continue

            # single tokens
            for t in sp:
                token_counter[t] += 1

            # adjacent pairs
            for i in range(len(sp) - 1):
                pair = f"{sp[i]} → {sp[i+1]}"
                pair_counter[pair] += 1

            # full stack signature (max 4 displayed)
            stack_sig = " | ".join(sp[:4])
            if stack_sig:
                stack_counter[stack_sig] += 1

        def _top(counter: Counter[str]) -> list[dict[str, Any]]:
            return [
                {"pattern": k, "count": int(v)} for k, v in counter.most_common(limit)
            ]

        return {
            "store_id": store_id,
            "window_days": days,
            "top_tokens": _top(token_counter),
            "top_pairs": _top(pair_counter),
            "top_stacks": _top(stack_counter),
        }
    except Exception as e:
        logger.error(f"Analytics prompt patterns failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

