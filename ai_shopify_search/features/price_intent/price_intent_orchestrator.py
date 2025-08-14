#!/usr/bin/env python3
"""
Price Intent Orchestrator Module

This module provides the main orchestration for price intent functionality.
"""

import logging
import re
from typing import Optional, Tuple

from .gpt_price_analyzer import GPTPriceAnalyzer
from .price_formatter import PriceFormatter
from .price_parser import PriceParser
from .price_pattern_extractor import PricePatternExtractor
from .price_statistics import PriceStatistics

logger = logging.getLogger(__name__)


class PriceIntentOrchestrator:
    """
    Main orchestrator for price intent functionality.

    Provides a unified interface for all price intent operations
    including pattern extraction, GPT analysis, statistics, and formatting.
    """

    def __init__(self):
        """Initialize the price intent orchestrator."""
        self.pattern_extractor = PricePatternExtractor()
        self.price_parser = PriceParser()
        self.gpt_analyzer = GPTPriceAnalyzer()
        self.price_statistics = PriceStatistics()
        self.price_formatter = PriceFormatter()
        logger.info("Initialized PriceIntentOrchestrator")

        # Keywords that imply price intent without explicit numbers
        self._keywords_pattern = re.compile(
            r"\b(goedkoop|cheap|budget|premium|duur|expensive)\b",
            re.IGNORECASE,
        )
        self._cheap_pattern = re.compile(r"\b(goedkoop|cheap|budget)\b", re.IGNORECASE)
        self._premium_pattern = re.compile(r"\b(premium|duur|expensive)\b", re.IGNORECASE)

    def has_price_keywords(self, query: str) -> bool:
        """Return True if the query contains price-intent keywords without needing numbers."""
        try:
            if not query:
                return False
            return bool(self._keywords_pattern.search(query))
        except Exception:
            return False

    def classify_price_keywords(self, query: str) -> str:
        """Classify keywords into 'cheap', 'premium', or '' if none."""
        try:
            if not query:
                return ""
            if self._cheap_pattern.search(query):
                return "cheap"
            if self._premium_pattern.search(query):
                return "premium"
            return ""
        except Exception:
            return ""

    def get_price_range(
        self, query: str, store_id: Optional[str] = None, db=None
    ) -> Tuple[Optional[float], Optional[float], float, str]:
        """
        Get price range with confidence and method, including improved fallback to store statistics.

        Args:
            query: Query string to analyze

        Returns:
            Tuple of (min_price, max_price, confidence, method)
        """
        try:
            if not query or not query.strip():
                return None, None, 0.0, "empty"

            # Try regex pattern extraction first
            min_p, max_p, confidence = self.pattern_extractor.extract_price_intent(
                query
            )
            if min_p is not None or max_p is not None:
                return min_p, max_p, confidence, "regex"

            # Try GPT fallback with improved error handling
            store_stats = self.price_statistics.get_store_price_statistics(
                store_id=store_id, db=db
            )
            min_p, max_p, confidence = self.gpt_analyzer.analyze_price_intent_sync(
                query, store_stats
            )
            if min_p is not None or max_p is not None:
                return min_p, max_p, confidence, "gpt"

            # Final fallback to store statistics (faster)
            stats = store_stats
            logger.info(
                f"Using store statistics fallback: budget={stats['budget']:.0f}, premium={stats['premium']:.0f}"
            )
            return stats["budget"], stats["premium"], 0.3, "fallback"

        except Exception as e:
            logger.error(f"Error getting price range for query '{query}': {e}")
            return None, None, 0.0, "error"

    def clean_query_from_price_intent(self, query: str) -> str:
        """
        Clean query from price intent.

        Args:
            query: Query string to clean

        Returns:
            Cleaned query string
        """
        try:
            return self.price_formatter.clean_query_from_price_intent(query)

        except Exception as e:
            logger.error(f"Error cleaning query from price intent: {e}")
            return query

    def format_price_message(
        self, min_price: Optional[float], max_price: Optional[float]
    ) -> str:
        """
        Format user-friendly price message.

        Args:
            min_price: Minimum price
            max_price: Maximum price

        Returns:
            Formatted price message
        """
        try:
            return self.price_formatter.format_price_message(min_price, max_price)

        except Exception as e:
            logger.error(f"Error formatting price message: {e}")
            return ""

    def extract_price_intent(
        self, query: str
    ) -> Tuple[Optional[float], Optional[float], float]:
        """
        Extract price intent using pattern extraction.

        Args:
            query: Query string to analyze

        Returns:
            Tuple of (min_price, max_price, confidence)
        """
        try:
            return self.pattern_extractor.extract_price_intent(query)

        except Exception as e:
            logger.error(f"Error extracting price intent: {e}")
            return None, None, 0.0

    def get_store_price_statistics(self) -> dict:
        """
        Get store price statistics.

        Returns:
            Dictionary with price statistics
        """
        try:
            return self.price_statistics.get_store_price_statistics()

        except Exception as e:
            logger.error(f"Error getting store price statistics: {e}")
            return self.price_statistics.get_store_statistics_fallback()

    def analyze_price_intent_comprehensive(self, query: str) -> dict:
        """
        Perform comprehensive price intent analysis.

        Args:
            query: Query string to analyze

        Returns:
            Dictionary with comprehensive analysis results
        """
        try:
            # Extract price intent using patterns
            min_price, max_price, confidence = (
                self.pattern_extractor.extract_price_intent(query)
            )

            # Get store statistics
            store_stats = self.price_statistics.get_store_price_statistics()

            # Try GPT if pattern extraction failed
            if min_price is None and max_price is None:
                min_price, max_price, confidence = (
                    self.gpt_analyzer.analyze_price_intent_sync(query, store_stats)
                )
                method = "gpt"
            else:
                method = "regex"

            # Format price message
            price_message = self.price_formatter.format_price_message(
                min_price, max_price
            )

            # Clean query
            cleaned_query = self.price_formatter.clean_query_from_price_intent(query)

            # Extract all patterns
            all_patterns = self.pattern_extractor.extract_all_patterns(query)

            return {
                "query": query,
                "cleaned_query": cleaned_query,
                "min_price": min_price,
                "max_price": max_price,
                "confidence": confidence,
                "method": method,
                "price_message": price_message,
                "patterns": all_patterns,
                "store_stats": store_stats,
                "has_price_intent": min_price is not None or max_price is not None,
            }

        except Exception as e:
            logger.error(f"Error performing comprehensive price intent analysis: {e}")
            return {
                "query": query,
                "cleaned_query": query,
                "min_price": None,
                "max_price": None,
                "confidence": 0.0,
                "method": "error",
                "price_message": "",
                "patterns": [],
                "store_stats": self.price_statistics.get_store_statistics_fallback(),
                "has_price_intent": False,
            }

    def validate_price_range(
        self, min_price: Optional[float], max_price: Optional[float]
    ) -> bool:
        """
        Validate price range values.

        Args:
            min_price: Minimum price
            max_price: Maximum price

        Returns:
            True if price range is valid, False otherwise
        """
        try:
            return self.price_parser.validate_price_range(min_price, max_price)

        except Exception as e:
            logger.error(f"Error validating price range: {e}")
            return False

    def normalize_price_range(
        self, min_price: Optional[float], max_price: Optional[float]
    ) -> tuple[Optional[float], Optional[float]]:
        """
        Normalize price range by ensuring min_price <= max_price.

        Args:
            min_price: Minimum price
            max_price: Maximum price

        Returns:
            Tuple of (normalized_min_price, normalized_max_price)
        """
        try:
            return self.price_parser.normalize_price_range(min_price, max_price)

        except Exception as e:
            logger.error(f"Error normalizing price range: {e}")
            return min_price, max_price
