#!/usr/bin/env python3
"""
Price Pattern Extractor Module

This module provides price pattern extraction logic for the price intent system.
"""

import logging
import re
from typing import Optional, Tuple

from .price_parser import PriceParser

logger = logging.getLogger(__name__)

# Constants
CONFIDENCE_SCORES = {
    "range_pattern": 0.95,
    "below_pattern": 0.9,
    "above_pattern": 0.9,
    "exact_pattern": 0.85,
}

# Regex patterns with named groups
RANGE_PATTERN = re.compile(
    r"\b(?:(?:tussen|between)\s+(?P<min>\d+(?:[.,]\d+)?)\s+(?:en|and)\s+(?P<max>\d+(?:[.,]\d+)?)|"
    r"(?P<min2>\d+(?:[.,]\d+)?)\s*[-–—]\s*(?P<max2>\d+(?:[.,]\d+)?)\s*(?:euro|€)?|"
    r"(?:€|euro)\s*(?P<min3>\d+(?:[.,]\d+)?)\s*[-–—]\s*(?P<max3>\d+(?:[.,]\d+)?))",
    re.IGNORECASE,
)

BELOW_PATTERN = re.compile(
    r"\b(?:(?:onder|below|less than|max|tot)\s+(?:€|euro\s+)?(?P<max>\d+(?:[.,]\d+)?)|"
    r"(?:€|euro)\s*(?P<max2>\d+(?:[.,]\d+)?)\s*(?:of minder|or less))",
    re.IGNORECASE,
)

ABOVE_PATTERN = re.compile(
    r"\b(?:(?:boven|above|more than|min|vanaf)\s+(?:€|euro\s+)?(?P<min>\d+(?:[.,]\d+)?)|"
    r"(?:€|euro)\s*(?P<min2>\d+(?:[.,]\d+)?)\s*(?:of meer|or more))",
    re.IGNORECASE,
)

EXACT_PATTERN = re.compile(
    r"\b(?:(?P<price>\d+(?:[.,]\d+)?)\s*(?:euro|€)|"
    r"(?:€|euro)\s*(?P<price2>\d+(?:[.,]\d+)?)|"
    r"(?:ongeveer|about|rond|around)\s+(?:€|euro\s+)?(?P<price3>\d+(?:[.,]\d+)?))",
    re.IGNORECASE,
)


class PricePatternExtractor:
    """
    Extractor for price patterns from text.

    Provides methods for extracting various price patterns from query strings.
    """

    def __init__(self):
        """Initialize the price pattern extractor."""
        self.price_parser = PriceParser()
        logger.info("Initialized PricePatternExtractor")

    def extract_price_intent(
        self, query: str
    ) -> Tuple[Optional[float], Optional[float], float]:
        """
        Extract price intent using combined regex patterns with confidence scoring.

        Args:
            query: Query string to analyze

        Returns:
            Tuple of (min_price, max_price, confidence)
        """
        try:
            query = query.lower().strip()

            # Check range patterns
            min_val, max_val, confidence = self._extract_range_pattern(query)
            if min_val is not None or max_val is not None:
                return min_val, max_val, confidence

            # Check below patterns
            min_val, max_val, confidence = self._extract_below_pattern(query)
            if min_val is not None or max_val is not None:
                return min_val, max_val, confidence

            # Check above patterns
            min_val, max_val, confidence = self._extract_above_pattern(query)
            if min_val is not None or max_val is not None:
                return min_val, max_val, confidence

            # Check exact patterns
            min_val, max_val, confidence = self._extract_exact_pattern(query)
            if min_val is not None or max_val is not None:
                return min_val, max_val, confidence

            return None, None, 0.0

        except Exception as e:
            logger.error(f"Error extracting price intent from query '{query}': {e}")
            return None, None, 0.0

    def _extract_range_pattern(
        self, query: str
    ) -> Tuple[Optional[float], Optional[float], float]:
        """
        Extract price range pattern from query.

        Args:
            query: Query string to analyze

        Returns:
            Tuple of (min_price, max_price, confidence)
        """
        try:
            if match := RANGE_PATTERN.search(query):
                min_val = self.price_parser.parse_price(
                    match.group("min") or match.group("min2") or match.group("min3")
                )
                max_val = self.price_parser.parse_price(
                    match.group("max") or match.group("max2") or match.group("max3")
                )
                return min_val, max_val, CONFIDENCE_SCORES["range_pattern"]
            return None, None, 0.0

        except Exception as e:
            logger.error(f"Error extracting range pattern from query '{query}': {e}")
            return None, None, 0.0

    def _extract_below_pattern(
        self, query: str
    ) -> Tuple[Optional[float], Optional[float], float]:
        """
        Extract price below pattern from query.

        Args:
            query: Query string to analyze

        Returns:
            Tuple of (min_price, max_price, confidence)
        """
        try:
            if match := BELOW_PATTERN.search(query):
                max_val = self.price_parser.parse_price(
                    match.group("max") or match.group("max2")
                )
                return None, max_val, CONFIDENCE_SCORES["below_pattern"]
            return None, None, 0.0

        except Exception as e:
            logger.error(f"Error extracting below pattern from query '{query}': {e}")
            return None, None, 0.0

    def _extract_above_pattern(
        self, query: str
    ) -> Tuple[Optional[float], Optional[float], float]:
        """
        Extract price above pattern from query.

        Args:
            query: Query string to analyze

        Returns:
            Tuple of (min_price, max_price, confidence)
        """
        try:
            if match := ABOVE_PATTERN.search(query):
                min_val = self.price_parser.parse_price(
                    match.group("min") or match.group("min2")
                )
                return min_val, None, CONFIDENCE_SCORES["above_pattern"]
            return None, None, 0.0

        except Exception as e:
            logger.error(f"Error extracting above pattern from query '{query}': {e}")
            return None, None, 0.0

    def _extract_exact_pattern(
        self, query: str
    ) -> Tuple[Optional[float], Optional[float], float]:
        """
        Extract exact price pattern from query.

        Args:
            query: Query string to analyze

        Returns:
            Tuple of (min_price, max_price, confidence)
        """
        try:
            if match := EXACT_PATTERN.search(query):
                price = self.price_parser.parse_price(
                    match.group("price")
                    or match.group("price2")
                    or match.group("price3")
                )
                # Create a range around the exact price (±10%)
                min_val = price * 0.9
                max_val = price * 1.1
                return min_val, max_val, CONFIDENCE_SCORES["exact_pattern"]
            return None, None, 0.0

        except Exception as e:
            logger.error(f"Error extracting exact pattern from query '{query}': {e}")
            return None, None, 0.0

    def extract_all_patterns(self, query: str) -> list[dict]:
        """
        Extract all price patterns from query.

        Args:
            query: Query string to analyze

        Returns:
            List of dictionaries with pattern information
        """
        try:
            patterns = []
            query = query.lower().strip()

            # Extract range patterns
            min_val, max_val, confidence = self._extract_range_pattern(query)
            if min_val is not None or max_val is not None:
                patterns.append(
                    {
                        "type": "range",
                        "min_price": min_val,
                        "max_price": max_val,
                        "confidence": confidence,
                    }
                )

            # Extract below patterns
            min_val, max_val, confidence = self._extract_below_pattern(query)
            if min_val is not None or max_val is not None:
                patterns.append(
                    {
                        "type": "below",
                        "min_price": min_val,
                        "max_price": max_val,
                        "confidence": confidence,
                    }
                )

            # Extract above patterns
            min_val, max_val, confidence = self._extract_above_pattern(query)
            if min_val is not None or max_val is not None:
                patterns.append(
                    {
                        "type": "above",
                        "min_price": min_val,
                        "max_price": max_val,
                        "confidence": confidence,
                    }
                )

            # Extract exact patterns
            min_val, max_val, confidence = self._extract_exact_pattern(query)
            if min_val is not None or max_val is not None:
                patterns.append(
                    {
                        "type": "exact",
                        "min_price": min_val,
                        "max_price": max_val,
                        "confidence": confidence,
                    }
                )

            return patterns

        except Exception as e:
            logger.error(f"Error extracting all patterns from query '{query}': {e}")
            return []

    def has_price_intent(self, query: str) -> bool:
        """
        Check if query has any price intent.

        Args:
            query: Query string to analyze

        Returns:
            True if query has price intent, False otherwise
        """
        try:
            min_price, max_price, confidence = self.extract_price_intent(query)
            return min_price is not None or max_price is not None

        except Exception as e:
            logger.error(f"Error checking price intent for query '{query}': {e}")
            return False
