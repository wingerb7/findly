#!/usr/bin/env python3
"""
Search Orchestrator - Main orchestration of the AI search flow.
Handles the coordination between different search components and fallback strategies.
"""

import asyncio
import logging
import time
from typing import Any, Dict, List, Optional, Tuple, Union

from sqlalchemy.orm import Session

from ai_shopify_search.api.schemas import ConversationalRefinements
from ai_shopify_search.core.embeddings import generate_embedding
from ai_shopify_search.core.models import Product
from ai_shopify_search.core.search_response import SearchResponseBuilder

# Import our new modules
from ai_shopify_search.core.vector_search_utils import VectorSearchUtils
from ai_shopify_search.features.adaptive_filters import AdaptiveFilterOrchestrator
from ai_shopify_search.features.fallback_logic import FallbackLogic
from ai_shopify_search.features.refinement_agent import ConversationalRefinementAgent
from ai_shopify_search.features.search_logging import SearchLogging
from ai_shopify_search.utils.embedding_utils import EmbeddingUtils
from ai_shopify_search.utils.privacy.privacy_utils import sanitize_log_data
from ai_shopify_search.utils.sanitization import SearchSanitizer
from ai_shopify_search.utils.search.fuzzy_search import FuzzySearch
from ai_shopify_search.utils.validation.validation import sanitize_search_query
from ai_shopify_search.features.price_intent.price_intent_orchestrator import (
    PriceIntentOrchestrator,
)

logger = logging.getLogger(__name__)


class SearchOrchestrator:
    """Main orchestrator for AI-powered semantic search with vector embeddings."""

    def __init__(self, cache_service, analytics_service):
        self.cache_service = cache_service
        self.analytics_service = analytics_service
        self.max_retries = 3
        self.retry_delay = 1.0
        self.fuzzy_search = FuzzySearch()

        # Initialize components
        self._initialize_components()

    def _initialize_components(self):
        """Initialize all search components with error handling."""
        try:
            self.refinement_agent = ConversationalRefinementAgent()
            logger.info("ConversationalRefinementAgent initialized")
        except Exception as e:
            logger.warning(f"Failed to initialize ConversationalRefinementAgent: {e}")
            self.refinement_agent = None

        try:
            self.adaptive_filters = AdaptiveFilterOrchestrator()
            logger.info("AdaptiveFilterEngine initialized")
        except Exception as e:
            logger.warning(f"Failed to initialize AdaptiveFilterEngine: {e}")
            self.adaptive_filters = None

        # Initialize our new modules
        self.vector_search = VectorSearchUtils()
        self.fallback_logic = FallbackLogic()
        self.search_logging = SearchLogging(self.analytics_service)
        self.response_builder = SearchResponseBuilder()
        self.sanitizer = SearchSanitizer()
        self.embedding_utils = EmbeddingUtils()
        self.price_intent = PriceIntentOrchestrator()

    async def search_products(
        self,
        db: Session,
        query: str,
        page: int = 1,
        limit: int = 25,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        user_agent: Optional[str] = None,
        ip_address: Optional[str] = None,
        similarity_threshold: float = 0.7,
        store_id: Optional[str] = None,
        stacked_prompts: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Main AI search method for text-based product search.

        Args:
            db: Database session
            query: Search query
            page: Page number
            limit: Results per page
            min_price: Minimum price filter
            max_price: Maximum price filter
            user_agent: User agent string
            ip_address: IP address
            similarity_threshold: Minimum similarity score
            store_id: Store identifier

        Returns:
            Search results with metadata
        """
        start_time = time.time()

        try:
            # Validate database session
            if db is None:
                logger.error("❌ [SEARCH] Database session is None in search_products")
                return self.response_builder.create_error_response(
                    query, "Database session not available", page, limit
                )

            # Log search start
            self.search_logging.log_search_start(
                query,
                page,
                limit,
                store_id=store_id,
                min_price=min_price,
                max_price=max_price,
            )

            # Sanitize and validate query
            sanitized_query = self.sanitizer.sanitize_search_query(query)
            if not sanitized_query:
                logger.warning(
                    f"⚠️ [SEARCH] Query became empty after sanitization: '{query}'"
                )
                return self.response_builder.create_empty_response(query, page, limit)

            # Result cache: return hit immediately (cache key includes filters/paging)
            try:
                cache_key = self.cache_service.generate_key(
                    "ai_search:result",
                    store_id=store_id or "",
                    query=sanitized_query,
                    page=page,
                    limit=limit,
                    min_price=min_price,
                    max_price=max_price,
                    sim=similarity_threshold,
                )
                cached = await self.cache_service.get(cache_key)
                if cached:
                    logger.info("Cache hit for search result")
                    return cached
            except Exception:
                pass

            # Lightweight NL→EN synonym expansion to improve embeddings (colors/types/gender)
            try:
                sanitized_query = self._expand_query_synonyms(sanitized_query)
            except Exception:
                pass

            # Validate search parameters
            is_valid, error_msg = self.sanitizer.validate_search_parameters(
                sanitized_query, page, limit, min_price, max_price
            )
            if not is_valid:
                return self.response_builder.create_error_response(
                    query, error_msg, page, limit
                )

            # Price intent: derive store-aware min/max if not explicitly provided
            effective_min = min_price
            effective_max = max_price
            try:
                if effective_min is None and effective_max is None:
                    # Only apply price intent if query contains price keywords or explicit numbers
                    has_keywords = self.price_intent.has_price_keywords(sanitized_query)
                    regex_min, regex_max, regex_conf = self.price_intent.extract_price_intent(
                        sanitized_query
                    )
                    should_apply = has_keywords or (regex_min is not None or regex_max is not None)

                    if should_apply:
                        # If only qualitative keywords exist (cheap/premium), bias the side
                        # by using store stats for that side when GPT/regex returns None
                        cls = self.price_intent.classify_price_keywords(sanitized_query)
                        pi_min, pi_max, pi_conf, pi_method = self.price_intent.get_price_range(
                            sanitized_query, store_id=store_id, db=db
                        )
                        # Clean query from price keywords and numbers
                        sanitized_query = self.price_intent.clean_query_from_price_intent(
                            sanitized_query
                        )
                        if pi_min is not None:
                            effective_min = pi_min
                        if pi_max is not None:
                            effective_max = pi_max
                        if pi_min is not None or pi_max is not None:
                            logger.info(
                                f"💰 [SEARCH] Applied price intent ({pi_method}): {effective_min} - {effective_max}"
                            )
            except Exception as e:
                logger.debug(f"[PRICE INTENT] Skipped due to: {e}")

            # Generate embedding for the query
            logger.info(
                f"🔍 [SEARCH] Generating embedding for query: '{sanitized_query}'"
            )
            embedding = await self.embedding_utils.generate_embedding_with_retry(
                sanitized_query
            )

            if not embedding:
                logger.error(
                    f"❌ [SEARCH] Failed to generate embedding for query: '{sanitized_query}'"
                )
                return self.response_builder.create_error_response(
                    query, "Failed to generate embedding", page, limit
                )

            # Execute vector search
            try:
                results, total_count = self.vector_search.build_search_query(
                    db=db,
                    embedding_str=embedding,
                    min_price=effective_min,
                    max_price=effective_max,
                    page=page,
                    limit=limit,
                    similarity_threshold=similarity_threshold,
                    store_id=store_id,
                )
            except Exception as e:
                logger.error(f"❌ [SEARCH] Vector search failed: {e}")
                # Fallback to text search
                results, total_count = (
                    await self.fallback_logic.fallback_text_search_simple(
                        db, sanitized_query, page, limit, min_price, max_price, store_id
                    )
                )

            # Simple relevance re-ranking (language-agnostic)
            try:
                results = self._rerank_results_simple(sanitized_query, results)
            except Exception as e:
                logger.debug(f"[RERANK] Skipped simple rerank due to: {e}")

            # Create response
            response = self.response_builder.create_response(
                query=sanitized_query,
                results=results,
                total_count=total_count,
                page=page,
                limit=limit,
                min_price=effective_min,
                max_price=effective_max,
                fallback_used=False,
                similarity_threshold=similarity_threshold,
            )

            # Track analytics
            search_time = time.time() - start_time
            # Include stacked_prompts in filters so suggestions can learn
            base_filters = {"store_id": store_id, "min_price": effective_min, "max_price": effective_max}
            if stacked_prompts:
                base_filters["stacked_prompts"] = stacked_prompts

            await self.search_logging.track_search_analytics(
                query=sanitized_query,
                result_count=len(results),
                total_count=total_count,
                search_time=search_time,
                user_agent=user_agent,
                ip_address=ip_address,
                fallback_used=False,
                db=db,
                page=page,
                limit=limit,
                search_type="ai",
                filters=base_filters,
                cache_hit=False,
            )

            # Log search completion
            self.search_logging.log_search_complete(
                sanitized_query, len(results), total_count, search_time
            )

            logger.info(
                f"✅ [SEARCH COMPLETE] Query: '{sanitized_query}', Results: {len(results)}, Time: {search_time:.2f}s"
            )
            # Store result in cache (short TTL for demos)
            try:
                await self.cache_service.set(cache_key, response, ttl=600)
            except Exception:
                pass

            return response

        except Exception as e:
            logger.error(f"❌ [SEARCH ERROR] Query: '{query}', Error: {e}")
            return self.response_builder.create_error_response(
                query, str(e), page, limit
            )

    def _rerank_results_simple(self, query: str, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Language-agnostic lightweight reranker.

        Boosts items with exact token overlap in title/vendor without introducing domain rules.
        Keeps original order stable when scores tie.
        """
        if not results or not query:
            return results

        tokens = [t for t in query.lower().split() if len(t) > 1]
        token_set = set(tokens)
        # NL→EN color/gender maps for boosting
        color_map = {
            "blauw": "blue",
            "zwart": "black",
            "wit": "white",
            "rood": "red",
            "groen": "green",
            "grijs": "grey",
            "bruin": "brown",
            "zilver": "silver",
            "geel": "yellow",
            "roze": "pink",
            "paars": "purple",
            "navy": "navy",
        }
        gender_map = {
            "heren": "men",
            "man": "men",
            "dames": "women",
            "vrouw": "women",
            "jongens": "boys",
            "meisjes": "girls",
            "unisex": "unisex",
        }
        # Expand token set with mapped values for matching
        expanded_tokens = set(token_set)
        for t in list(token_set):
            if t in color_map:
                expanded_tokens.add(color_map[t])
            if t in gender_map:
                expanded_tokens.add(gender_map[t])
        if not tokens:
            return results

        def score_item(idx: int, item: Dict[str, Any]) -> float:
            s = 0.0
            title = (item.get("title") or "").lower()
            vendor = (item.get("vendor") or "").lower()
            ptype = (item.get("product_type") or "").lower()
            pa = item.get("product_attributes") or {}
            colors = [str(c).lower() for c in (pa.get("colors") or [])]
            gender = str(pa.get("gender") or "").lower()

            # Title token hits
            title_hits = sum(1 for t in tokens if t in title)
            if title_hits:
                s += 0.05 * title_hits

            # Vendor hit
            if vendor and any(t in vendor for t in tokens):
                s += 0.03

            # Product type token hit (tiny boost)
            if ptype and any(t in ptype for t in tokens):
                s += 0.02

            # Color boost
            if colors:
                color_hits = 0
                for col in colors:
                    if col in expanded_tokens:
                        color_hits += 1
                if color_hits:
                    s += 0.08 * color_hits

            # Gender boost
            if gender and gender in expanded_tokens:
                s += 0.05

            # Optional: use model similarity if present
            sim = item.get("similarity") or item.get("score")
            if isinstance(sim, (int, float)):
                s += float(sim) * 0.001  # tiny tie-breaker

            # Original position as final tie-breaker (stable sort)
            return s + (0.0000001 * (len(results) - idx))

        indexed = list(enumerate(results))
        indexed.sort(key=lambda x: score_item(x[0], x[1]), reverse=True)
        return [it for _, it in indexed]

    def _expand_query_synonyms(self, q: str) -> str:
        """Append simple NL→EN synonyms to the query to improve embedding recall."""
        base = q.lower()
        add: List[str] = []
        color_map = {
            "blauw": "blue",
            "zwart": "black",
            "wit": "white",
            "rood": "red",
            "groen": "green",
            "grijs": "grey",
            "bruin": "brown",
            "zilver": "silver",
            "geel": "yellow",
            "roze": "pink",
            "paars": "purple",
            "navy": "navy",
        }
        type_map = {
            "broek": "pants",
            "spijkerbroek": "jeans",
            "jeans": "jeans",
            "jurk": "dress",
            "shirt": "shirt",
            "overhemd": "shirt",
            "tshirt": "tshirt",
            "t-shirt": "tshirt",
            "sneakers": "shoes",
            "schoenen": "shoes",
            "handtas": "handbag",
            "zonnebril": "sunglasses",
            "sandalen": "sandals",
            "slippers": "flip flops",
            "hakken": "heels",
        }
        gender_map = {
            "heren": "men",
            "man": "men",
            "dames": "women",
            "vrouw": "women",
            "jongens": "boys",
            "meisjes": "girls",
            "unisex": "unisex",
        }
        words = base.split()
        for w in words:
            if w in color_map:
                add.append(color_map[w])
            if w in type_map:
                add.append(type_map[w])
            if w in gender_map:
                add.append(gender_map[w])
        if not add:
            return q
        return f"{q} {' '.join(add)}"

    async def search_with_fallback(
        self, db: Session, query: str, page: int = 1, limit: int = 25, **kwargs
    ) -> Dict[str, Any]:
        """
        Search with fallback to text search if no embeddings found.

        Args:
            db: Database session
            query: Search query
            page: Page number
            limit: Results per page
            **kwargs: Additional search parameters

        Returns:
            Search results with fallback if needed
        """
        if db is None:
            logger.error("❌ [SEARCH] Database session is None in search_with_fallback")
            return self.response_builder.create_error_response(
                query, "Database session not available", page, limit
            )

        try:
            # Try AI search first
            logger.info(f"🔍 [SEARCH] Attempting AI search for query: '{query}'")
            return await self.search_products(db, query, page, limit, **kwargs)
        except Exception as e:
            logger.warning(
                f"⚠️ [SEARCH] AI search failed, falling back to text search: {e}"
            )
            try:
                return await self.fallback_logic.fallback_text_search(
                    db, query, page, limit, **kwargs
                )
            except Exception as fallback_error:
                logger.error(
                    f"❌ [SEARCH] Both AI search and fallback failed: {fallback_error}"
                )
                return self.response_builder.create_error_response(
                    query, f"Search failed: {str(e)}", page, limit
                )

    async def apply_conversational_refinements(
        self,
        query: str,
        results: List[Dict[str, Any]],
        refinements: ConversationalRefinements,
    ) -> List[Dict[str, Any]]:
        """Apply conversational refinements to search results."""
        if not self.refinement_agent:
            logger.warning("⚠️ [REFINEMENT] ConversationalRefinementAgent not available")
            return results

        try:
            logger.info(
                f"🔍 [REFINEMENT] Applying conversational refinements to {len(results)} results"
            )
            refined_results = await self.refinement_agent.apply_refinements(
                query=query, results=results, refinements=refinements
            )
            logger.info(
                f"✅ [REFINEMENT] Applied refinements, returned {len(refined_results)} results"
            )
            return refined_results
        except Exception as e:
            logger.error(
                f"❌ [REFINEMENT] Failed to apply conversational refinements: {e}"
            )
            return results

    async def apply_adaptive_filters(
        self,
        results: List[Dict[str, Any]],
        query: str,
        user_context: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """Apply adaptive filters to search results."""
        if not self.adaptive_filters:
            logger.warning("⚠️ [ADAPTIVE] AdaptiveFilterOrchestrator not available")
            return results

        try:
            logger.info(
                f"🔍 [ADAPTIVE] Applying adaptive filters to {len(results)} results"
            )
            filtered_results = await self.adaptive_filters.apply_filters(
                results=results, query=query, user_context=user_context
            )
            logger.info(
                f"✅ [ADAPTIVE] Applied filters, returned {len(filtered_results)} results"
            )
            return filtered_results
        except Exception as e:
            logger.error(f"❌ [ADAPTIVE] Failed to apply adaptive filters: {e}")
            return results
