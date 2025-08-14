#!/usr/bin/env python3
"""
Conversation Orchestrator Module

This module provides the main conversation orchestration functionality.
"""

import logging
from typing import Any, Dict, Optional

from .conversation_actions import ConversationAction
from .conversation_state import ConversationState
from .filter_modifier import FilterModifier
from .query_interpreter import QueryInterpreter
from .session_manager import SessionManager

logger = logging.getLogger(__name__)


class ConversationOrchestrator:
    """
    Main orchestrator for conversational context management.

    Coordinates all conversation-related operations including session management,
    query interpretation, and filter modifications.
    """

    def __init__(self, redis_client=None):
        """
        Initialize conversation orchestrator.

        Args:
            redis_client: Redis client instance (optional)
        """
        self.session_manager = SessionManager(redis_client)
        self.query_interpreter = QueryInterpreter()
        self.filter_modifier = FilterModifier()
        logger.info("Initialized ConversationOrchestrator")

    def create_session(self, user_id: Optional[str] = None) -> str:
        """
        Create a new conversation session.

        Args:
            user_id: Optional user ID to link the session to

        Returns:
            Session ID
        """
        return self.session_manager.create_session(user_id)

    def get_session(self, session_id: str) -> Optional[ConversationState]:
        """
        Get conversation session state.

        Args:
            session_id: Session ID

        Returns:
            ConversationState or None if not found
        """
        return self.session_manager.get_session(session_id)

    def update_session(self, session_id: str, **updates) -> bool:
        """
        Update conversation session state.

        Args:
            session_id: Session ID
            **updates: Fields to update

        Returns:
            True if successful, False otherwise
        """
        return self.session_manager.update_session(session_id, **updates)

    def add_search_to_history(
        self, session_id: str, search_data: Dict[str, Any]
    ) -> bool:
        """
        Add search result to conversation history.

        Args:
            session_id: Session ID
            search_data: Search data to add

        Returns:
            True if successful, False otherwise
        """
        return self.session_manager.add_search_to_history(session_id, search_data)

    def add_refinement_to_history(
        self, session_id: str, refinement_data: Dict[str, Any]
    ) -> bool:
        """
        Add refinement action to conversation history.

        Args:
            session_id: Session ID
            refinement_data: Refinement data to add

        Returns:
            True if successful, False otherwise
        """
        return self.session_manager.add_refinement_to_history(
            session_id, refinement_data
        )

    def interpret_conversational_query(
        self, session_id: str, user_input: str
    ) -> Dict[str, Any]:
        """
        Interpret conversational input like 'nee, duurder' or 'meer blauw'.

        Args:
            session_id: Session ID
            user_input: User input to interpret

        Returns:
            Dictionary with interpreted action and data
        """
        try:
            state = self.get_session(session_id)
            if not state:
                return {"action": "new_search", "query": user_input}

            # Interpret the query
            interpretation = self.query_interpreter.interpret_conversational_query(
                user_input
            )

            # Add current filters to the interpretation if available
            if state.current_filters:
                interpretation["current_filters"] = state.current_filters

            return interpretation

        except Exception as e:
            logger.error(f"Error interpreting conversational query: {e}")
            return {"action": "new_search", "query": user_input}

    def apply_conversational_modification(
        self, current_filters: Dict[str, Any], modification: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Apply conversational modification to current filters.

        Args:
            current_filters: Current filter state
            modification: Modification to apply

        Returns:
            Modified filters
        """
        return self.filter_modifier.apply_conversational_modification(
            current_filters, modification
        )

    def process_conversational_query(
        self, session_id: str, user_input: str
    ) -> Dict[str, Any]:
        """
        Process a conversational query end-to-end.

        Args:
            session_id: Session ID
            user_input: User input to process

        Returns:
            Dictionary with processed result
        """
        try:
            # Get current session state
            state = self.get_session(session_id)
            if not state:
                return {"action": "new_search", "query": user_input}

            # Interpret the query
            interpretation = self.interpret_conversational_query(session_id, user_input)

            # Apply modifications if needed
            if interpretation.get("action") != "new_search":
                modified_filters = self.apply_conversational_modification(
                    state.current_filters, interpretation
                )
                interpretation["modified_filters"] = modified_filters

            return interpretation

        except Exception as e:
            logger.error(f"Error processing conversational query: {e}")
            return {"action": "new_search", "query": user_input}

    def cleanup_expired_sessions(self) -> int:
        """
        Clean up expired sessions (called periodically).

        Returns:
            Number of sessions cleaned up
        """
        return self.session_manager.cleanup_expired_sessions()

    def get_user_sessions(self, user_id: str) -> list:
        """
        Get all sessions for a user.

        Args:
            user_id: User ID

        Returns:
            List of session IDs
        """
        return self.session_manager.get_user_sessions(user_id)

    def delete_session(self, session_id: str) -> bool:
        """
        Delete a conversation session.

        Args:
            session_id: Session ID

        Returns:
            True if successful, False otherwise
        """
        return self.session_manager.delete_session(session_id)
