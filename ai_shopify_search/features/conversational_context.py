#!/usr/bin/env python3
"""
Conversational Context Module - Backward Compatibility Layer

This module provides backward compatibility for the old conversational_context interface.
It now uses the new modular structure under the hood.
"""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

from .conversational_context import (
    ConversationAction,
    ConversationOrchestrator,
    ConversationState,
)

logger = logging.getLogger(__name__)

# Initialize the orchestrator
_orchestrator = ConversationOrchestrator()


# Backward compatibility functions
def create_session(user_id: Optional[str] = None) -> str:
    """
    Create a new conversation session.

    Args:
        user_id: Optional user ID to link the session to

    Returns:
        Session ID
    """
    return _orchestrator.create_session(user_id)


def get_session(session_id: str) -> Optional[ConversationState]:
    """
    Get conversation session state.

    Args:
        session_id: Session ID

    Returns:
        ConversationState or None if not found
    """
    return _orchestrator.get_session(session_id)


def update_session(session_id: str, **updates) -> bool:
    """
    Update conversation session state.

    Args:
        session_id: Session ID
        **updates: Fields to update

    Returns:
        True if successful, False otherwise
    """
    return _orchestrator.update_session(session_id, **updates)


def add_search_to_history(session_id: str, search_data: Dict[str, Any]) -> bool:
    """
    Add search result to conversation history.

    Args:
        session_id: Session ID
        search_data: Search data to add

    Returns:
        True if successful, False otherwise
    """
    return _orchestrator.add_search_to_history(session_id, search_data)


def add_refinement_to_history(session_id: str, refinement_data: Dict[str, Any]) -> bool:
    """
    Add refinement action to conversation history.

    Args:
        session_id: Session ID
        refinement_data: Refinement data to add

    Returns:
        True if successful, False otherwise
    """
    return _orchestrator.add_refinement_to_history(session_id, refinement_data)


def interpret_conversational_query(session_id: str, user_input: str) -> Dict[str, Any]:
    """
    Interpret conversational input like 'nee, duurder' or 'meer blauw'.

    Args:
        session_id: Session ID
        user_input: User input to interpret

    Returns:
        Dictionary with interpreted action and data
    """
    return _orchestrator.interpret_conversational_query(session_id, user_input)


def apply_conversational_modification(
    current_filters: Dict[str, Any], modification: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Apply conversational modification to current filters.

    Args:
        current_filters: Current filter state
        modification: Modification to apply

    Returns:
        Modified filters
    """
    return _orchestrator.apply_conversational_modification(
        current_filters, modification
    )


def cleanup_expired_sessions() -> int:
    """
    Clean up expired sessions (called periodically).

    Returns:
        Number of sessions cleaned up
    """
    return _orchestrator.cleanup_expired_sessions()


# Export the orchestrator for advanced usage
ConversationalContextManager = ConversationOrchestrator
conversational_context_manager = _orchestrator
