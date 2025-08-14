"""
Conversational Search Router - Handles conversational search interactions
Enables users to have ongoing conversations with the search system
"""

import json
import logging
import os
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ai_shopify_search.core.cache_manager import get_redis_client
from ai_shopify_search.core.database import get_db, get_store_db
from ai_shopify_search.services.service_factory import get_search_orchestrator

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/conversational", tags=["conversational"])

# Analytics logging setup
ANALYTICS_DIR = "logs/conversational_analytics"
os.makedirs(ANALYTICS_DIR, exist_ok=True)


def log_conversational_analytics(event_type: str, data: Dict[str, Any]):
    """Log conversational analytics data to JSON files"""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        date_str = datetime.now().strftime("%Y-%m-%d")

        # Create daily log file
        log_file = os.path.join(ANALYTICS_DIR, f"conversational_{date_str}.jsonl")

        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "data": data,
        }

        with open(log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")

        logger.info(f"Logged {event_type} event to {log_file}")

    except Exception as e:
        logger.error(f"Failed to log analytics: {e}")


class ConversationalContextManager:
    """Simple conversational context manager for session management"""

    def __init__(self, redis_client=None):
        self.redis_client = redis_client
        self.sessions = {}  # In-memory storage for simplicity

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session by ID"""
        return self.sessions.get(session_id)

    def create_session(
        self, session_id: str, initial_data: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Create a new session"""
        session = {
            "session_id": session_id,
            "current_query": "",
            "current_filters": {},
            "search_history": [],
            "refinement_history": [],
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
        }
        if initial_data:
            session.update(initial_data)
        self.sessions[session_id] = session
        return session

    def update_session(self, session_id: str, **kwargs):
        """Update session data"""
        if session_id not in self.sessions:
            self.create_session(session_id)

        self.sessions[session_id].update(kwargs)
        self.sessions[session_id]["updated_at"] = datetime.now().isoformat()

    def interpret_conversational_query(
        self, session_id: str, feedback: str
    ) -> Dict[str, Any]:
        """Interpret conversational feedback"""
        feedback_lower = feedback.lower()

        interpretation = {"action": "unknown", "confidence": 0.5, "modifications": {}}

        # Simple interpretation logic
        if any(word in feedback_lower for word in ["duurder", "duur", "prijs", "kost"]):
            interpretation["action"] = "increase_price"
            interpretation["confidence"] = 0.8
            interpretation["modifications"] = {"price_direction": "up"}
        elif any(word in feedback_lower for word in ["goedkoper", "cheap", "budget"]):
            interpretation["action"] = "decrease_price"
            interpretation["confidence"] = 0.8
            interpretation["modifications"] = {"price_direction": "down"}
        elif any(word in feedback_lower for word in ["blauw", "blue"]):
            interpretation["action"] = "filter_color"
            interpretation["confidence"] = 0.7
            interpretation["modifications"] = {"color": "blue"}
        elif any(word in feedback_lower for word in ["rood", "red"]):
            interpretation["action"] = "filter_color"
            interpretation["confidence"] = 0.7
            interpretation["modifications"] = {"color": "red"}
        elif any(
            word in feedback_lower for word in ["anders", "different", "iets anders"]
        ):
            interpretation["action"] = "different_style"
            interpretation["confidence"] = 0.6
            interpretation["modifications"] = {"style_change": True}
        elif any(word in feedback_lower for word in ["meer", "more", "extra"]):
            interpretation["action"] = "more_results"
            interpretation["confidence"] = 0.7
            interpretation["modifications"] = {"increase_limit": True}

        return interpretation

    def apply_conversational_modification(
        self, current_filters: Dict[str, Any], interpretation: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Apply conversational modifications to filters"""
        modified_filters = current_filters.copy()

        action = interpretation.get("action")
        modifications = interpretation.get("modifications", {})

        if action == "increase_price":
            # Increase max price by 20%
            current_max = modified_filters.get("max_price", 1000)
            modified_filters["max_price"] = int(current_max * 1.2)
        elif action == "decrease_price":
            # Decrease max price by 20%
            current_max = modified_filters.get("max_price", 1000)
            modified_filters["max_price"] = int(current_max * 0.8)
        elif action == "filter_color":
            modified_filters["color"] = modifications.get("color")
        elif action == "more_results":
            modified_filters["limit"] = modified_filters.get("limit", 10) * 2

        return modified_filters

    def add_search_to_history(self, session_id: str, search_data: Dict[str, Any]):
        """Add search to session history"""
        if session_id not in self.sessions:
            self.create_session(session_id)

        self.sessions[session_id]["search_history"].append(search_data)
        self.sessions[session_id]["current_query"] = search_data.get("query", "")

    def add_refinement_to_history(
        self, session_id: str, refinement_data: Dict[str, Any]
    ):
        """Add refinement to session history"""
        if session_id not in self.sessions:
            self.create_session(session_id)

        self.sessions[session_id]["refinement_history"].append(refinement_data)


class ConversationalSearchRequest(BaseModel):
    query: str
    session_id: Optional[str] = None
    store_id: Optional[str] = None
    page: int = 1
    limit: int = 25


class ConversationalRefineRequest(BaseModel):
    session_id: str
    feedback: str  # e.g., "nee, duurder", "meer blauw", "iets anders"
    store_id: Optional[str] = None
    page: int = 1
    limit: int = 25


class ConversationalResponse(BaseModel):
    session_id: str
    query: str
    results: List[Dict[str, Any]]
    pagination: Dict[str, Any]
    conversational_refinements: Optional[Dict[str, Any]] = None
    applied_modifications: Optional[Dict[str, Any]] = None
    message: str


def get_conversational_context_manager():
    """Get conversational context manager instance"""
    # TODO: Implement conversational context manager
    return None


@router.post("/search")
async def conversational_search(request: ConversationalSearchRequest):
    """Perform conversational search with session management"""
    try:
        # Get Redis client
        redis_client = get_redis_client()

        # TODO: Implement conversational context manager
        context_manager = None

        # Create or get session
        if not request.session_id:
            request.session_id = str(uuid.uuid4())

        # Store search in context
        if context_manager:
            context_manager.add_search_to_history(
                request.session_id,
                {
                    "query": request.query,
                    "store_id": request.store_id,
                    "page": request.page,
                    "limit": request.limit,
                    "timestamp": "now",
                },
            )

        # Call the main search API
        async with httpx.AsyncClient() as client:
            search_params = {
                "query": request.query,
                "page": request.page,
                "limit": request.limit,
            }
            if request.store_id:
                search_params["store_id"] = request.store_id

            response = await client.get(
                "http://localhost:8000/api/products/search", params=search_params
            )

            if response.status_code != 200:
                logger.error(
                    f"Search API returned status {response.status_code}: {response.text}"
                )
                # Return empty results instead of raising exception
                return ConversationalResponse(
                    session_id=request.session_id,
                    query=request.query,
                    results=[],
                    pagination={
                        "page": request.page,
                        "limit": request.limit,
                        "total": 0,
                        "pages": 0,
                    },
                    conversational_refinements={},
                    message=f"Search failed with status {response.status_code}",
                )

            search_data = response.json()

            # Log search analytics
            log_conversational_analytics(
                "search",
                {
                    "session_id": request.session_id,
                    "query": request.query,
                    "store_id": request.store_id,
                    "page": request.page,
                    "limit": request.limit,
                    "result_count": len(search_data.get("results", [])),
                    "total_results": search_data.get("pagination", {}).get("total", 0),
                    "search_type": "conversational",
                    "conversational_refinements_count": len(
                        search_data.get("conversational_refinements", {}).get(
                            "refinements", []
                        )
                    ),
                    "response_time": (
                        response.elapsed.total_seconds()
                        if hasattr(response, "elapsed")
                        else None
                    ),
                },
            )

            return ConversationalResponse(
                session_id=request.session_id,
                query=request.query,
                results=search_data.get("results", []),
                pagination=search_data.get(
                    "pagination",
                    {
                        "page": request.page,
                        "limit": request.limit,
                        "total": 0,
                        "pages": 0,
                    },
                ),
                conversational_refinements=search_data.get(
                    "conversational_refinements", {}
                ),
                message="Search completed successfully",
            )

    except Exception as e:
        logger.error(f"Conversational search error: {e}")
        # Return error response instead of raising exception
        return ConversationalResponse(
            session_id=(
                request.session_id
                if hasattr(request, "session_id")
                else str(uuid.uuid4())
            ),
            query=request.query if hasattr(request, "query") else "",
            results=[],
            pagination={
                "page": request.page if hasattr(request, "page") else 1,
                "limit": request.limit if hasattr(request, "limit") else 25,
                "total": 0,
                "pages": 0,
            },
            conversational_refinements={},
            message=f"Search error: {str(e)}",
        )


@router.post("/refine")
async def conversational_refine(request: ConversationalRefineRequest):
    """Refine search based on conversational feedback"""
    try:
        # Get Redis client
        redis_client = get_redis_client()
        context_manager = ConversationalContextManager(redis_client)

        # Get or create current session
        session = context_manager.get_session(request.session_id)
        if not session:
            session = context_manager.create_session(request.session_id)

        # Interpret the feedback
        interpretation = context_manager.interpret_conversational_query(
            request.session_id, request.feedback
        )

        logger.info(f"Interpreted feedback '{request.feedback}' as: {interpretation}")

        # Apply modifications to current filters
        current_filters = session.get("current_filters", {}).copy()
        modified_filters = context_manager.apply_conversational_modification(
            current_filters, interpretation
        )

        # Update session with new filters
        context_manager.update_session(
            request.session_id,
            current_filters=modified_filters,
            previous_query=session.get("current_query", ""),
            previous_filters=current_filters,
        )

        # Store refinement in history
        context_manager.add_refinement_to_history(
            request.session_id,
            {
                "feedback": request.feedback,
                "interpretation": interpretation,
                "old_filters": current_filters,
                "new_filters": modified_filters,
                "timestamp": datetime.now().isoformat(),
            },
        )

        # Build new search query with modified filters
        search_params = {
            "query": session.get("current_query", "refined search"),
            "page": request.page,
            "limit": request.limit,
        }

        # Add price filters if modified
        if modified_filters.get("max_price"):
            search_params["max_price"] = modified_filters["max_price"]
        if modified_filters.get("min_price"):
            search_params["min_price"] = modified_filters["min_price"]

        if request.store_id:
            search_params["store_id"] = request.store_id

        # Perform new search with modified filters
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "http://localhost:8000/api/products/search", params=search_params
            )

            if response.status_code != 200:
                logger.error(
                    f"Refined search failed with status {response.status_code}: {response.text}"
                )
                return ConversationalResponse(
                    session_id=request.session_id,
                    query=session.get("current_query", "refined search"),
                    results=[],
                    pagination={
                        "page": request.page,
                        "limit": request.limit,
                        "total": 0,
                        "pages": 0,
                    },
                    conversational_refinements={},
                    applied_modifications={
                        "feedback": request.feedback,
                        "interpretation": interpretation,
                        "error": f"Search failed with status {response.status_code}",
                    },
                    message=f"Refined search failed with status {response.status_code}",
                )

            search_data = response.json()

            # Create modification summary
            applied_modifications = {
                "feedback": request.feedback,
                "interpretation": interpretation,
                "filters_changed": modified_filters,
                "old_filters": current_filters,
                "new_filters": modified_filters,
            }

            # Log refinement analytics
            log_conversational_analytics(
                "refine",
                {
                    "session_id": request.session_id,
                    "feedback": request.feedback,
                    "interpretation": interpretation,
                    "store_id": request.store_id,
                    "result_count": len(search_data.get("results", [])),
                    "total_results": search_data.get("pagination", {}).get("total", 0),
                    "applied_modifications": applied_modifications,
                },
            )

            return ConversationalResponse(
                session_id=request.session_id,
                query=session.get("current_query", "refined search"),
                results=search_data.get("results", []),
                pagination=search_data.get(
                    "pagination",
                    {
                        "page": request.page,
                        "limit": request.limit,
                        "total": 0,
                        "pages": 0,
                    },
                ),
                conversational_refinements=search_data.get(
                    "conversational_refinements", {}
                ),
                applied_modifications=applied_modifications,
                message=f"Refined search completed: {interpretation.get('action', 'unknown')} applied",
            )

    except Exception as e:
        logger.error(f"Conversational refine error: {e}")
        return ConversationalResponse(
            session_id=request.session_id,
            query="",
            results=[],
            pagination={
                "page": request.page,
                "limit": request.limit,
                "total": 0,
                "pages": 0,
            },
            conversational_refinements={},
            applied_modifications={"feedback": request.feedback, "error": str(e)},
            message=f"Refinement error: {str(e)}",
        )


@router.get("/test-interpretation")
async def test_interpretation(
    user_input: str = Query(..., description="User input to interpret"),
    session_id: str = Query(..., description="Session ID"),
):
    """Test endpoint for interpreting conversational input"""
    try:
        redis_client = get_redis_client()
        context_manager = ConversationalContextManager(redis_client)

        interpretation = context_manager.interpret_conversational_query(
            session_id, user_input
        )

        # Log interpretation test
        log_conversational_analytics(
            "interpretation_test",
            {
                "session_id": session_id,
                "user_input": user_input,
                "interpretation": interpretation,
            },
        )

        return {
            "user_input": user_input,
            "session_id": session_id,
            "interpretation": interpretation,
        }
    except Exception as e:
        logger.error(f"Test interpretation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics/summary")
async def get_analytics_summary():
    """Get summary of conversational analytics"""
    try:
        import glob
        from collections import defaultdict

        analytics_data = {
            "total_searches": 0,
            "total_refinements": 0,
            "total_sessions": 0,
            "popular_queries": defaultdict(int),
            "popular_feedback": defaultdict(int),
            "store_usage": defaultdict(int),
            "refinement_types": defaultdict(int),
            "sessions": defaultdict(list),
        }

        # Read all analytics files
        log_files = glob.glob(os.path.join(ANALYTICS_DIR, "conversational_*.jsonl"))

        for log_file in log_files:
            with open(log_file, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        entry = json.loads(line.strip())
                        event_type = entry["event_type"]
                        data = entry["data"]

                        if event_type == "search":
                            analytics_data["total_searches"] += 1
                            analytics_data["popular_queries"][data["query"]] += 1
                            analytics_data["store_usage"][data["store_id"]] += 1
                            analytics_data["sessions"][data["session_id"]].append(
                                {
                                    "type": "search",
                                    "query": data["query"],
                                    "result_count": data["result_count"],
                                    "timestamp": entry["timestamp"],
                                }
                            )

                        elif event_type == "refinement":
                            analytics_data["total_refinements"] += 1
                            analytics_data["popular_feedback"][data["feedback"]] += 1
                            analytics_data["refinement_types"][
                                data["interpretation"]["action"]
                            ] += 1
                            analytics_data["sessions"][data["session_id"]].append(
                                {
                                    "type": "refinement",
                                    "feedback": data["feedback"],
                                    "interpretation": data["interpretation"]["action"],
                                    "result_count": data["result_count"],
                                    "timestamp": entry["timestamp"],
                                }
                            )

                    except json.JSONDecodeError:
                        continue

        analytics_data["total_sessions"] = len(analytics_data["sessions"])

        # Convert defaultdict to regular dict for JSON serialization
        analytics_data["popular_queries"] = dict(analytics_data["popular_queries"])
        analytics_data["popular_feedback"] = dict(analytics_data["popular_feedback"])
        analytics_data["store_usage"] = dict(analytics_data["store_usage"])
        analytics_data["refinement_types"] = dict(analytics_data["refinement_types"])
        analytics_data["sessions"] = dict(analytics_data["sessions"])

        return analytics_data

    except Exception as e:
        logger.error(f"Analytics summary error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics/sessions/{session_id}")
async def get_session_analytics(session_id: str):
    """Get detailed analytics for a specific session"""
    try:
        import glob

        session_data = {
            "session_id": session_id,
            "events": [],
            "total_searches": 0,
            "total_refinements": 0,
            "queries": [],
            "feedback": [],
        }

        # Read all analytics files for this session
        log_files = glob.glob(os.path.join(ANALYTICS_DIR, "conversational_*.jsonl"))

        for log_file in log_files:
            with open(log_file, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        entry = json.loads(line.strip())
                        data = entry["data"]

                        if data.get("session_id") == session_id:
                            session_data["events"].append(entry)

                            if entry["event_type"] == "search":
                                session_data["total_searches"] += 1
                                session_data["queries"].append(data["query"])
                            elif entry["event_type"] == "refinement":
                                session_data["total_refinements"] += 1
                                session_data["feedback"].append(data["feedback"])

                    except json.JSONDecodeError:
                        continue

        return session_data

    except Exception as e:
        logger.error(f"Session analytics error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
