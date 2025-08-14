#!/usr/bin/env python3
"""
Price Formatter Module

This module provides price formatting utilities for the price intent system.
"""

import logging
import re
from typing import Optional

logger = logging.getLogger(__name__)

# Combined cleanup pattern
CLEANUP_PATTERN = re.compile(
    r"\b(?:(?:tussen|between)\s+\d+(?:[.,]\d+)?\s+(?:en|and)\s+\d+(?:[.,]\d+)?\s*(?:euro|€)?|"
    r"\d+(?:[.,]\d+)?\s*[-–—]\s*\d+(?:[.,]\d+)?\s*(?:euro|€)?|"
    r"(?:€|euro)\s*\d+(?:[.,]\d+)?\s*[-–—]\s*\d+(?:[.,]\d+)?|"
    r"(?:onder|below|less than|max|tot|boven|above|more than|min|vanaf)\s+(?:€|euro\s+)?\d+(?:[.,]\d+)?|"
    r"(?:€|euro)\s*\d+(?:[.,]\d+)?\s*(?:of minder|or less|of meer|or more)|"
    r"\d+(?:[.,]\d+)?\s*(?:euro|€)|"
    r"(?:€|euro)\s*\d+(?:[.,]\d+)?|"
    r"(?:ongeveer|about|rond|around)\s+(?:€|euro\s+)?\d+(?:[.,]\d+)?|"
    r"\b(?:cheap|goedkoop|budget|premium|duur|expensive)\b)",
    re.IGNORECASE,
)


class PriceFormatter:
    """
    Formatter for price-related text and values.

    Provides methods for formatting prices and cleaning price-related text.
    """

    def __init__(self):
        """Initialize the price formatter."""
        logger.info("Initialized PriceFormatter")

    def format_price_message(
        self,
        min_price: Optional[float],
        max_price: Optional[float],
        currency: str = "€",
    ) -> str:
        """
        Format user-friendly price message.

        Args:
            min_price: Minimum price
            max_price: Maximum price
            currency: Currency symbol

        Returns:
            Formatted price message
        """
        try:
            if min_price is None and max_price is None:
                return ""

            if min_price is not None and max_price is not None:
                if abs(max_price - min_price) < 0.01:
                    return f"Prijs: {currency}{min_price:.2f}"
                return f"Prijs: {currency}{min_price:.2f} - {currency}{max_price:.2f}"

            elif min_price is not None:
                return f"Prijs: vanaf {currency}{min_price:.2f}"

            elif max_price is not None:
                return f"Prijs: tot {currency}{max_price:.2f}"

            return ""

        except Exception as e:
            logger.error(f"Error formatting price message: {e}")
            return ""

    def clean_query_from_price_intent(self, query: str) -> str:
        """
        Clean query from price intent in one pass using combined regex.

        Args:
            query: Query string to clean

        Returns:
            Cleaned query string
        """
        try:
            if not query:
                return query

            # Remove all price patterns in one pass
            cleaned = CLEANUP_PATTERN.sub("", query)

            # Clean up whitespace
            cleaned = re.sub(r"\s+", " ", cleaned).strip()

            return cleaned if cleaned else query

        except Exception as e:
            logger.error(f"Error cleaning query from price intent: {e}")
            return query

    def format_price_range(
        self,
        min_price: Optional[float],
        max_price: Optional[float],
        currency: str = "€",
    ) -> str:
        """
        Format price range for display.

        Args:
            min_price: Minimum price
            max_price: Maximum price
            currency: Currency symbol

        Returns:
            Formatted price range string
        """
        try:
            if min_price is None and max_price is None:
                return ""

            if min_price is not None and max_price is not None:
                if abs(max_price - min_price) < 0.01:
                    return f"{currency}{min_price:.2f}"
                return f"{currency}{min_price:.2f} - {currency}{max_price:.2f}"

            elif min_price is not None:
                return f"vanaf {currency}{min_price:.2f}"

            elif max_price is not None:
                return f"tot {currency}{max_price:.2f}"

            return ""

        except Exception as e:
            logger.error(f"Error formatting price range: {e}")
            return ""

    def format_price_for_display(
        self, price: float, currency: str = "€", decimal_places: int = 2
    ) -> str:
        """
        Format single price for display.

        Args:
            price: Price to format
            currency: Currency symbol
            decimal_places: Number of decimal places

        Returns:
            Formatted price string
        """
        try:
            if price == int(price):
                return f"{currency}{int(price)}"
            else:
                return f"{currency}{price:.{decimal_places}f}"

        except Exception as e:
            logger.error(f"Error formatting price {price}: {e}")
            return f"{currency}{price}"

    def format_price_list(self, prices: list[float], currency: str = "€") -> list[str]:
        """
        Format a list of prices for display.

        Args:
            prices: List of prices to format
            currency: Currency symbol

        Returns:
            List of formatted price strings
        """
        try:
            return [self.format_price_for_display(price, currency) for price in prices]

        except Exception as e:
            logger.error(f"Error formatting price list: {e}")
            return []

    def extract_price_components(self, text: str) -> dict:
        """
        Extract price components from text.

        Args:
            text: Text to extract price components from

        Returns:
            Dictionary with price components
        """
        try:
            components = {
                "has_price": False,
                "min_price": None,
                "max_price": None,
                "currency": None,
                "price_type": None,
            }

            # Check for currency symbols
            if "€" in text or "euro" in text.lower():
                components["currency"] = "€"

            # Check for price patterns
            price_patterns = [
                r"\b\d+(?:[.,]\d+)?\s*(?:euro|€)",
                r"\b(?:€|euro)\s*\d+(?:[.,]\d+)?",
                r"\b\d+(?:[.,]\d+)?\s*[-–—]\s*\d+(?:[.,]\d+)?",
            ]

            for pattern in price_patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    components["has_price"] = True
                    break

            return components

        except Exception as e:
            logger.error(f"Error extracting price components: {e}")
            return {
                "has_price": False,
                "min_price": None,
                "max_price": None,
                "currency": None,
                "price_type": None,
            }

    def normalize_price_text(self, text: str) -> str:
        """
        Normalize price text for consistent formatting.

        Args:
            text: Text to normalize

        Returns:
            Normalized text
        """
        try:
            if not text:
                return text

            # Replace common price separators
            normalized = re.sub(r"[-–—]", "-", text)

            # Normalize currency symbols
            normalized = re.sub(r"\beuro\b", "€", normalized, flags=re.IGNORECASE)

            # Normalize decimal separators
            normalized = re.sub(r",(?=\d{2}\b)", ".", normalized)

            return normalized.strip()

        except Exception as e:
            logger.error(f"Error normalizing price text: {e}")
            return text
