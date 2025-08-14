#!/usr/bin/env python3
"""
Sanitization - Input validation and query cleaning.
Handles input validation, sanitization, and query cleaning operations.
"""

import logging
import re
from typing import Any, Dict, Optional, Tuple

from ai_shopify_search.utils.validation.validation import sanitize_search_query

logger = logging.getLogger(__name__)


class SearchSanitizer:
    """Handles input validation and query sanitization."""

    def __init__(self):
        self.logger = logger
        self.min_query_length = 1
        self.max_query_length = 200
        self.min_page = 1
        self.max_limit = 100

    def sanitize_search_query(self, query: str) -> str:
        """Sanitize and clean search query."""
        if not query or not isinstance(query, str):
            return ""

        # Use the existing sanitize_search_query function
        try:
            sanitized = sanitize_search_query(query)
            # Unit normalization and synonym mapping to improve recall
            sanitized = self._normalize_units_and_synonyms(sanitized)
            logger.debug(
                f"🔍 [SANITIZATION] Sanitized query: '{query}' -> '{sanitized}'"
            )
            return sanitized
        except Exception as e:
            logger.warning(f"⚠️ [SANITIZATION] Failed to sanitize query '{query}': {e}")
            # Fallback: basic cleaning + normalization
            return self._normalize_units_and_synonyms(self._basic_clean_query(query))

    def _basic_clean_query(self, query: str) -> str:
        """Basic query cleaning as fallback."""
        if not query:
            return ""

        # Remove extra whitespace
        cleaned = re.sub(r"\s+", " ", query.strip())

        # Remove special characters that might cause issues
        cleaned = re.sub(r'[<>"\']', "", cleaned)

        # Limit length
        if len(cleaned) > self.max_query_length:
            cleaned = cleaned[: self.max_query_length]

        return cleaned

    def _normalize_units_and_synonyms(self, query: str) -> str:
        """Normalize units like '90cm' -> '90 cm' and map common synonyms."""
        if not query:
            return ""
        q = query
        try:
            # Join variants like '90cm' -> '90 cm'
            q = re.sub(
                r"\b(\d+)\s*(cm|mm|m|inch|in|hz)\b",
                lambda m: f"{m.group(1)} {m.group(2)}",
                q,
                flags=re.IGNORECASE,
            )
            # Normalize unit words
            replacements = {
                r"\bcentimeter\b": "cm",
                r"\bcentimeters\b": "cm",
                r"\bmillimeter\b": "mm",
                r"\bmillimeters\b": "mm",
                r"\bmeters\b": "m",
                r"\binches\b": "inch",
                r"\bherz\b": "hz",
            }
            for pat, rep in replacements.items():
                q = re.sub(pat, rep, q, flags=re.IGNORECASE)

            # Synonym mapping for better matching
            synonyms = {
                r"\bcomputer\b": "laptop",
                r"\bpc\b": "laptop",
                r"\bnotebook\b": "laptop",
                r"\bbureau\b": "desk",
                r"\bcoffee table\b": "salontafel",
            }
            for pat, rep in synonyms.items():
                q = re.sub(pat, rep, q, flags=re.IGNORECASE)

            # Collapse extra whitespace
            q = re.sub(r"\s+", " ", q).strip()
            return q
        except Exception:
            return query

    def validate_search_parameters(
        self,
        query: str,
        page: int,
        limit: int,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
    ) -> Tuple[bool, Optional[str]]:
        """Validate search parameters and return (is_valid, error_message)."""
        # Validate query
        if not query or not query.strip():
            return False, "Query cannot be empty"

        if len(query.strip()) < self.min_query_length:
            return (
                False,
                f"Query must be at least {self.min_query_length} character(s) long",
            )

        if len(query) > self.max_query_length:
            return False, f"Query cannot exceed {self.max_query_length} characters"

        # Validate page
        if not isinstance(page, int) or page < self.min_page:
            return False, f"Page must be at least {self.min_page}"

        # Validate limit
        if not isinstance(limit, int) or limit < 1 or limit > self.max_limit:
            return False, f"Limit must be between 1 and {self.max_limit}"

        # Validate price range
        if min_price is not None and max_price is not None:
            if not isinstance(min_price, (int, float)) or not isinstance(
                max_price, (int, float)
            ):
                return False, "Price values must be numeric"

            if min_price < 0 or max_price < 0:
                return False, "Price values cannot be negative"

            if min_price > max_price:
                return False, "Minimum price cannot be greater than maximum price"

        return True, None

    def validate_store_id(self, store_id: Optional[str]) -> Tuple[bool, Optional[str]]:
        """Validate store ID format."""
        if store_id is None:
            return True, None

        if not isinstance(store_id, str):
            return False, "Store ID must be a string"

        if not store_id.strip():
            return False, "Store ID cannot be empty"

        # Check for valid characters (alphanumeric, hyphens, underscores)
        if not re.match(r"^[a-zA-Z0-9_-]+$", store_id):
            return (
                False,
                "Store ID can only contain alphanumeric characters, hyphens, and underscores",
            )

        if len(store_id) > 100:
            return False, "Store ID cannot exceed 100 characters"

        return True, None

    def sanitize_price_range(
        self, min_price: Optional[float], max_price: Optional[float]
    ) -> Tuple[Optional[float], Optional[float]]:
        """Sanitize price range values."""
        try:
            if min_price is not None:
                min_price = float(min_price)
                if min_price < 0:
                    min_price = 0

            if max_price is not None:
                max_price = float(max_price)
                if max_price < 0:
                    max_price = 0

            # Ensure min_price <= max_price
            if min_price is not None and max_price is not None:
                if min_price > max_price:
                    min_price, max_price = max_price, min_price

            return min_price, max_price

        except (ValueError, TypeError) as e:
            logger.warning(f"⚠️ [SANITIZATION] Failed to sanitize price range: {e}")
            return None, None

    def sanitize_similarity_threshold(self, threshold: Optional[float]) -> float:
        """Sanitize similarity threshold value."""
        if threshold is None:
            return 0.7  # Default threshold

        try:
            threshold = float(threshold)
            # Clamp between 0.0 and 1.0
            threshold = max(0.0, min(1.0, threshold))
            return threshold
        except (ValueError, TypeError) as e:
            logger.warning(
                f"⚠️ [SANITIZATION] Failed to sanitize similarity threshold: {e}"
            )
            return 0.7  # Default threshold

    def validate_and_sanitize_filters(
        self, filters: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[str]]:
        """Validate and sanitize search filters."""
        sanitized_filters = {}

        # Handle price filters
        min_price = filters.get("min_price")
        max_price = filters.get("max_price")

        if min_price is not None or max_price is not None:
            sanitized_min, sanitized_max = self.sanitize_price_range(
                min_price, max_price
            )
            if sanitized_min is not None:
                sanitized_filters["min_price"] = sanitized_min
            if sanitized_max is not None:
                sanitized_filters["max_price"] = sanitized_max

        # Handle similarity threshold
        threshold = filters.get("similarity_threshold")
        if threshold is not None:
            sanitized_filters["similarity_threshold"] = (
                self.sanitize_similarity_threshold(threshold)
            )

        # Handle store_id
        store_id = filters.get("store_id")
        if store_id is not None:
            is_valid, error_msg = self.validate_store_id(store_id)
            if is_valid:
                sanitized_filters["store_id"] = store_id.strip()
            else:
                return {}, error_msg

        return sanitized_filters, None

    def clean_query_for_logging(self, query: str) -> str:
        """Clean query for safe logging (remove sensitive information)."""
        if not query:
            return ""

        # Remove potential sensitive information
        # This is a basic implementation - enhance based on your needs
        cleaned = query.strip()

        # Remove email-like patterns
        cleaned = re.sub(
            r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", "[EMAIL]", cleaned
        )

        # Remove phone-like patterns
        cleaned = re.sub(r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b", "[PHONE]", cleaned)

        # Remove credit card-like patterns
        cleaned = re.sub(r"\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b", "[CARD]", cleaned)

        return cleaned

    def validate_pagination_parameters(
        self, page: int, limit: int
    ) -> Tuple[bool, Optional[str]]:
        """Validate pagination parameters specifically."""
        if not isinstance(page, int) or page < self.min_page:
            return False, f"Page must be an integer >= {self.min_page}"

        if not isinstance(limit, int) or limit < 1 or limit > self.max_limit:
            return False, f"Limit must be an integer between 1 and {self.max_limit}"

        return True, None
