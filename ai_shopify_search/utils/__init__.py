#!/usr/bin/env python3
"""
Utilities package for Findly AI Search.

Contains utility functions organized in subpackages:
- validation: Input validation and security
- search: Search-related utilities
- privacy: Privacy and data protection
- error_handling: Error handling utilities
- sanitization: Input validation and query cleaning
- embedding_utils: Embedding generation and management
"""

from .embedding_utils import EmbeddingUtils
from .error_handling import BaseError, DatabaseError, ValidationError, handle_errors
from .privacy.privacy_utils import (
    PRIVACY_CONFIG,
    DataRetentionManager,
    anonymize_ip,
    generate_session_id,
    is_session_expired,
    sanitize_log_data,
    sanitize_user_agent,
)
from .sanitization import SearchSanitizer
from .search.fuzzy_search import FuzzySearch
from .search.vector_search import (
    get_embedding_vector_string,
    search_similar_products,
    search_similar_products_with_filters,
    test_vector_similarity,
)
from .validation.validation import (
    AISearchQuery,
    AnalyticsQuery,
    generate_secure_cache_key,
    log_security_event,
    sanitize_search_query,
    validate_price_range,
    validate_rate_limit_identifier,
)

__all__ = [
    # Validation utilities
    "AISearchQuery",
    "AnalyticsQuery",
    "sanitize_search_query",
    "validate_price_range",
    "generate_secure_cache_key",
    "validate_rate_limit_identifier",
    "log_security_event",
    # Search utilities
    "FuzzySearch",
    "search_similar_products",
    "search_similar_products_with_filters",
    "get_embedding_vector_string",
    "test_vector_similarity",
    # Privacy utilities
    "sanitize_log_data",
    "anonymize_ip",
    "sanitize_user_agent",
    "generate_session_id",
    "is_session_expired",
    "DataRetentionManager",
    "PRIVACY_CONFIG",
    # Error handling utilities
    "BaseError",
    "ValidationError",
    "DatabaseError",
    "handle_errors",
    # New utility modules
    "SearchSanitizer",
    "EmbeddingUtils",
]
