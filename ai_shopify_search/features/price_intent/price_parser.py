#!/usr/bin/env python3
"""
Price Parser Module

This module provides price parsing utilities for the price intent system.
"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Constants
PRICE_DECIMAL_SEPARATOR = ","
PRICE_DECIMAL_REPLACEMENT = "."


class PriceParser:
    """
    Parser for price strings and values.

    Provides methods for parsing price strings and converting them to float values.
    """

    def __init__(self):
        """Initialize the price parser."""
        logger.info("Initialized PriceParser")

    def parse_price(self, price_str: str) -> float:
        """
        Parse price string to float, handling commas and dots.

        Args:
            price_str: Price string to parse

        Returns:
            Parsed price as float

        Raises:
            ValueError: If price string cannot be parsed
        """
        try:
            if not price_str or not price_str.strip():
                raise ValueError("Empty price string")

            # Replace comma with dot for decimal separator
            normalized_price = price_str.replace(
                PRICE_DECIMAL_SEPARATOR, PRICE_DECIMAL_REPLACEMENT
            )

            # Remove any non-numeric characters except dots
            cleaned_price = "".join(
                c for c in normalized_price if c.isdigit() or c == "."
            )

            if not cleaned_price:
                raise ValueError(
                    f"No numeric content found in price string: {price_str}"
                )

            return float(cleaned_price)

        except Exception as e:
            logger.error(f"Error parsing price string '{price_str}': {e}")
            raise ValueError(f"Invalid price string: {price_str}")

    def parse_price_safe(self, price_str: str) -> Optional[float]:
        """
        Parse price string to float safely, returning None if parsing fails.

        Args:
            price_str: Price string to parse

        Returns:
            Parsed price as float or None if parsing fails
        """
        try:
            return self.parse_price(price_str)
        except (ValueError, TypeError):
            return None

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
            # Check if at least one price is provided
            if min_price is None and max_price is None:
                return False

            # Check if prices are positive
            if min_price is not None and min_price < 0:
                return False

            if max_price is not None and max_price < 0:
                return False

            # Check if min_price is less than max_price
            if min_price is not None and max_price is not None:
                if min_price > max_price:
                    return False

            return True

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
            if min_price is None and max_price is None:
                return None, None

            if min_price is not None and max_price is not None:
                # Swap if min_price > max_price
                if min_price > max_price:
                    min_price, max_price = max_price, min_price

            return min_price, max_price

        except Exception as e:
            logger.error(f"Error normalizing price range: {e}")
            return min_price, max_price

    def format_price_for_display(self, price: float, currency: str = "€") -> str:
        """
        Format price for display.

        Args:
            price: Price to format
            currency: Currency symbol

        Returns:
            Formatted price string
        """
        try:
            if price == int(price):
                return f"{currency}{int(price)}"
            else:
                return f"{currency}{price:.2f}"

        except Exception as e:
            logger.error(f"Error formatting price {price}: {e}")
            return f"{currency}{price}"

    def extract_numeric_content(self, text: str) -> str:
        """
        Extract numeric content from text.

        Args:
            text: Text to extract numeric content from

        Returns:
            String containing only numeric characters and decimal separators
        """
        try:
            if not text:
                return ""

            # Extract numeric characters and decimal separators
            numeric_content = "".join(c for c in text if c.isdigit() or c in [".", ","])

            return numeric_content

        except Exception as e:
            logger.error(f"Error extracting numeric content from '{text}': {e}")
            return ""
