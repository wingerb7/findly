#!/usr/bin/env python3
"""
GPT Price Analyzer Module

This module provides GPT-based price analysis for the price intent system.
"""

import asyncio
import concurrent.futures
import json
import logging
from typing import Optional, Tuple

from ai_shopify_search.core.llm_provider import get_llm

logger = logging.getLogger(__name__)

# Constants
DEFAULT_TIMEOUT = 3.0
DEFAULT_MAX_TOKENS = 100
DEFAULT_TEMPERATURE = 0.1
DEFAULT_OVERALL_TIMEOUT = 5.0
CONFIDENCE_SCORES = {"gpt_fallback": 0.6}


class GPTPriceAnalyzer:
    """
    Analyzer for price intent using GPT.

    Provides methods for analyzing price intent using GPT fallback.
    """

    def __init__(
        self,
        timeout: float = DEFAULT_TIMEOUT,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        temperature: float = DEFAULT_TEMPERATURE,
    ):
        """
        Initialize the GPT price analyzer.

        Args:
            timeout: Timeout for GPT requests
            max_tokens: Maximum tokens for GPT responses
            temperature: Temperature for GPT responses
        """
        self.timeout = timeout
        self.max_tokens = max_tokens
        self.temperature = temperature
        logger.info(
            f"Initialized GPTPriceAnalyzer with timeout={timeout}, max_tokens={max_tokens}, temperature={temperature}"
        )

    async def analyze_price_intent(
        self, query: str, store_stats: dict
    ) -> Tuple[Optional[float], Optional[float], float]:
        """
        Analyze price intent using GPT with improved timeout and error handling.

        Args:
            query: Query string to analyze
            store_stats: Store price statistics

        Returns:
            Tuple of (min_price, max_price, confidence)
        """
        try:
            prompt = self._build_prompt(query, store_stats)

            async with asyncio.timeout(self.timeout):
                content = get_llm().generate_chat(
                    messages=[
                        {"role": "system", "content": "Price analysis expert. Return valid JSON only."},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=self.temperature,
                    max_tokens=self.max_tokens,
                ).strip()
            if not content:
                logger.warning(f"GPT returned empty response for query: {query[:50]}")
                return None, None, 0.0

            result = json.loads(content)
            min_price = result.get("min_price")
            max_price = result.get("max_price")

            if min_price is not None and max_price is not None:
                min_price, max_price = float(min_price), float(max_price)
                if min_price > max_price:
                    min_price, max_price = max_price, min_price

            logger.info(
                f"GPT price intent successful: {min_price}-{max_price} for query: {query[:50]}"
            )
            return min_price, max_price, CONFIDENCE_SCORES["gpt_fallback"]

        except asyncio.TimeoutError:
            logger.warning(f"GPT timeout after {self.timeout}s for query: {query[:50]}")
            return None, None, 0.0
        except json.JSONDecodeError as e:
            logger.error(f"GPT returned invalid JSON: {e} for query: {query[:50]}")
            return None, None, 0.0
        except Exception as e:
            logger.error(
                f"GPT fallback failed: {type(e).__name__}: {e} for query: {query[:50]}"
            )
            return None, None, 0.0

    def _build_prompt(self, query: str, store_stats: dict) -> str:
        """
        Build prompt for GPT analysis.

        Args:
            query: Query string to analyze
            store_stats: Store price statistics

        Returns:
            Formatted prompt string
        """
        try:
            stats_text = f"min=€{store_stats.get('min', 10):.0f}, max=€{store_stats.get('max', 500):.0f}, budget=€{store_stats.get('budget', 50):.0f}, premium=€{store_stats.get('premium', 150):.0f}"

            prompt = f"""Analyze: '{query[:100]}' (truncated)
Store context: {stats_text}
Return JSON: {{"min_price": <number>, "max_price": <number>, "reason": "<short>"}}"""

            return prompt

        except Exception as e:
            logger.error(f"Error building prompt: {e}")
            return f"""Analyze: '{query[:100]}' (truncated)
Return JSON: {{"min_price": <number>, "max_price": <number>, "reason": "<short>"}}"""

    def analyze_price_intent_sync(
        self, query: str, store_stats: dict
    ) -> Tuple[Optional[float], Optional[float], float]:
        """
        Analyze price intent using GPT synchronously.

        Args:
            query: Query string to analyze
            store_stats: Store price statistics

        Returns:
            Tuple of (min_price, max_price, confidence)
        """
        try:
            # Check if we're already in an event loop
            try:
                loop = asyncio.get_running_loop()
                # We're in an async context, create a task with shorter timeout
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(
                        asyncio.run, self.analyze_price_intent(query, store_stats)
                    )
                    min_p, max_p, confidence = future.result(
                        timeout=DEFAULT_OVERALL_TIMEOUT
                    )
            except RuntimeError:
                # No event loop running, we can use asyncio.run
                min_p, max_p, confidence = asyncio.run(
                    self.analyze_price_intent(query, store_stats)
                )

            return min_p, max_p, confidence

        except concurrent.futures.TimeoutError:
            logger.warning(f"GPT fallback timeout for query: {query[:50]}")
            return None, None, 0.0
        except Exception as e:
            logger.error(f"GPT fallback error: {e} for query: {query[:50]}")
            return None, None, 0.0

    def analyze_price_intent_batch(
        self, queries: list[str], store_stats: dict
    ) -> list[dict]:
        """
        Analyze price intent for multiple queries.

        Args:
            queries: List of query strings to analyze
            store_stats: Store price statistics

        Returns:
            List of analysis results
        """
        try:
            results = []

            for query in queries:
                min_price, max_price, confidence = self.analyze_price_intent_sync(
                    query, store_stats
                )
                results.append(
                    {
                        "query": query,
                        "min_price": min_price,
                        "max_price": max_price,
                        "confidence": confidence,
                        "method": "gpt",
                    }
                )

            return results

        except Exception as e:
            logger.error(f"Error analyzing price intent batch: {e}")
            return []

    def validate_gpt_response(self, response: dict) -> bool:
        """
        Validate GPT response format.

        Args:
            response: GPT response to validate

        Returns:
            True if response is valid, False otherwise
        """
        try:
            required_fields = ["min_price", "max_price"]

            for field in required_fields:
                if field not in response:
                    return False

            # Check if at least one price is provided
            if response.get("min_price") is None and response.get("max_price") is None:
                return False

            return True

        except Exception as e:
            logger.error(f"Error validating GPT response: {e}")
            return False

    def extract_reasoning_from_response(self, response: dict) -> str:
        """
        Extract reasoning from GPT response.

        Args:
            response: GPT response

        Returns:
            Reasoning string
        """
        try:
            return response.get("reason", "No reasoning provided")

        except Exception as e:
            logger.error(f"Error extracting reasoning from response: {e}")
            return "Error extracting reasoning"
