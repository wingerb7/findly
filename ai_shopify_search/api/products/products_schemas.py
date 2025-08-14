#!/usr/bin/env python3
"""
Products Schemas Module

This module contains all Pydantic models and schemas for the products API.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class SearchRequest(BaseModel):
    """Search request model."""

    query: str
    page: int = 1
    limit: int = 25
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    similarity_threshold: float = 0.3
    store_id: Optional[str] = None
    stacked_prompts: Optional[List[str]] = None


class ProductImportResponse(BaseModel):
    """Product import response model."""

    imported_count: int
    failed_count: int
    errors: List[str]
    message: str
    import_id: Optional[str] = None
    new_or_updated: Optional[int] = None


class ImportProgressResponse(BaseModel):
    """Import progress response model."""

    id: str
    status: str
    total_items: int
    processed_items: int
    current_step: str
    percentage: float
    elapsed_time: float
    remaining_time: Optional[float] = None
    errors: List[str]
    warnings: List[str]
