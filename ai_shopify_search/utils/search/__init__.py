#!/usr/bin/env python3
"""
Search utilities for Findly AI Search.

Contains search-related utilities:
- Fuzzy search algorithms
- Vector similarity search with pgvector
- Search optimization
- Query processing
"""

from .fuzzy_search import FuzzySearch
from .vector_search import (
    get_embedding_vector_string,
    search_similar_products,
    search_similar_products_with_filters,
    test_vector_similarity,
)

__all__ = [
    "FuzzySearch",
    "search_similar_products",
    "search_similar_products_with_filters",
    "get_embedding_vector_string",
    "test_vector_similarity",
]
