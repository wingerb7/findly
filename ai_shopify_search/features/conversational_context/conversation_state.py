#!/usr/bin/env python3
"""
Conversation State Module

This module provides conversation state management functionality.
"""

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class ConversationState:
    """Current state of a conversation"""

    session_id: str
    user_id: Optional[str] = None
    current_query: str = ""
    previous_query: str = ""
    current_filters: Dict[str, Any] = None
    previous_filters: Dict[str, Any] = None
    search_history: List[Dict[str, Any]] = None
    refinement_history: List[Dict[str, Any]] = None
    created_at: datetime = None
    last_updated: datetime = None

    def __post_init__(self):
        """Initialize default values for optional fields."""
        if self.current_filters is None:
            self.current_filters = {}
        if self.previous_filters is None:
            self.previous_filters = {}
        if self.search_history is None:
            self.search_history = []
        if self.refinement_history is None:
            self.refinement_history = []
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.last_updated is None:
            self.last_updated = datetime.now()

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert conversation state to dictionary.

        Returns:
            Dictionary representation of the conversation state
        """
        return {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "current_query": self.current_query,
            "previous_query": self.previous_query,
            "current_filters": self.current_filters,
            "previous_filters": self.previous_filters,
            "search_history": self.search_history,
            "refinement_history": self.refinement_history,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "last_updated": (
                self.last_updated.isoformat() if self.last_updated else None
            ),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ConversationState":
        """
        Create conversation state from dictionary.

        Args:
            data: Dictionary data

        Returns:
            ConversationState instance
        """
        # Convert datetime strings back to datetime objects
        if "created_at" in data and data["created_at"]:
            data["created_at"] = datetime.fromisoformat(data["created_at"])
        if "last_updated" in data and data["last_updated"]:
            data["last_updated"] = datetime.fromisoformat(data["last_updated"])

        return cls(**data)

    def update(self, **updates) -> None:
        """
        Update conversation state with new values.

        Args:
            **updates: Fields to update
        """
        for key, value in updates.items():
            if hasattr(self, key):
                setattr(self, key, value)

        self.last_updated = datetime.now()

    def add_search_to_history(self, search_data: Dict[str, Any]) -> None:
        """
        Add search result to conversation history.

        Args:
            search_data: Search data to add
        """
        search_entry = {
            "timestamp": datetime.now().isoformat(),
            "query": search_data.get("query", ""),
            "result_count": search_data.get("result_count", 0),
            "filters": search_data.get("filters", {}),
            "refinements": search_data.get("refinements", []),
        }

        self.search_history.append(search_entry)

    def add_refinement_to_history(self, refinement_data: Dict[str, Any]) -> None:
        """
        Add refinement action to conversation history.

        Args:
            refinement_data: Refinement data to add
        """
        refinement_entry = {
            "timestamp": datetime.now().isoformat(),
            "action": refinement_data.get("action", ""),
            "refinement_id": refinement_data.get("refinement_id", ""),
            "user_feedback": refinement_data.get("user_feedback", ""),
            "applied_filters": refinement_data.get("applied_filters", {}),
        }

        self.refinement_history.append(refinement_entry)

    def get_recent_searches(self, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Get recent search history.

        Args:
            limit: Number of recent searches to return

        Returns:
            List of recent searches
        """
        return self.search_history[-limit:] if self.search_history else []

    def get_recent_refinements(self, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Get recent refinement history.

        Args:
            limit: Number of recent refinements to return

        Returns:
            List of recent refinements
        """
        return self.refinement_history[-limit:] if self.refinement_history else []
