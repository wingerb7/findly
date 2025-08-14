from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class Refinement(BaseModel):
    refinement_id: str
    type: str  # RefinementType enum value (e.g., "price", "style")
    title: str
    description: str
    action: str
    confidence: float
    priority: str  # RefinementPriority enum value (e.g., "high", "medium", "low")
    metadata: Optional[Dict[str, Any]] = None


class ConversationalRefinements(BaseModel):
    query_id: str = ""
    search_query: str = ""
    refinements: List[Refinement] = []
    total_refinements: int = 0
    confidence_score: float = 0.0
    generated_at: datetime = Field(default_factory=datetime.now)
    metadata: Optional[Dict[str, Any]] = None


class SearchResponse(BaseModel):
    results: List[Dict[str, Any]]
    pagination: Dict[str, Any]
    search_suggestions: Optional[Dict[str, Any]] = None
    conversational_refinements: ConversationalRefinements = Field(
        default_factory=ConversationalRefinements
    )
    store_insights: Optional[Dict[str, Any]] = None
    facets: Optional[Dict[str, Any]] = None
