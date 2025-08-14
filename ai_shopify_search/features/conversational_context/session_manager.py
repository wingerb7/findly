#!/usr/bin/env python3
"""
Session Manager Module

This module provides session management and Redis operations for conversational context.
"""

import json
import logging
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from .conversation_state import ConversationState

logger = logging.getLogger(__name__)

# Constants
DEFAULT_SESSION_TTL = 3600  # 1 hour
DEFAULT_USER_SESSION_TTL = 86400  # 24 hours
DEFAULT_MAX_HISTORY = 10


class SessionManager:
    """
    Manager for conversation sessions using Redis.

    Provides methods for creating, retrieving, updating, and managing conversation sessions.
    """

    def __init__(self, redis_client):
        """
        Initialize session manager.

        Args:
            redis_client: Redis client instance
        """
        self.redis = redis_client
        self.session_ttl = DEFAULT_SESSION_TTL
        self.max_history = DEFAULT_MAX_HISTORY
        logger.info("Initialized SessionManager")

    def _get_session_key(self, session_id: str) -> str:
        """
        Get Redis key for session.

        Args:
            session_id: Session ID

        Returns:
            Redis key for the session
        """
        return f"conversation:{session_id}"

    def _get_user_key(self, user_id: str) -> str:
        """
        Get Redis key for user sessions.

        Args:
            user_id: User ID

        Returns:
            Redis key for user sessions
        """
        return f"user_conversations:{user_id}"

    def create_session(self, user_id: Optional[str] = None) -> str:
        """
        Create a new conversation session.

        Args:
            user_id: Optional user ID to link the session to

        Returns:
            Session ID
        """
        session_id = str(uuid.uuid4())
        state = ConversationState(session_id=session_id, user_id=user_id)

        # Store in Redis
        session_key = self._get_session_key(session_id)
        self.redis.setex(
            session_key, self.session_ttl, json.dumps(state.to_dict(), default=str)
        )

        # Link to user if provided
        if user_id:
            user_key = self._get_user_key(user_id)
            self.redis.sadd(user_key, session_id)
            self.redis.expire(user_key, DEFAULT_USER_SESSION_TTL)  # 24 hours

        logger.info(f"Created conversation session: {session_id}")
        return session_id

    def get_session(self, session_id: str) -> Optional[ConversationState]:
        """
        Get conversation session state.

        Args:
            session_id: Session ID

        Returns:
            ConversationState or None if not found
        """
        try:
            session_key = self._get_session_key(session_id)
            data = self.redis.get(session_key)

            if not data:
                return None

            state_dict = json.loads(data)
            return ConversationState.from_dict(state_dict)

        except Exception as e:
            logger.error(f"Error getting session {session_id}: {e}")
            return None

    def update_session(self, session_id: str, **updates) -> bool:
        """
        Update conversation session state.

        Args:
            session_id: Session ID
            **updates: Fields to update

        Returns:
            True if successful, False otherwise
        """
        try:
            state = self.get_session(session_id)
            if not state:
                return False

            # Update fields
            state.update(**updates)

            # Store back to Redis
            session_key = self._get_session_key(session_id)
            self.redis.setex(
                session_key, self.session_ttl, json.dumps(state.to_dict(), default=str)
            )

            return True

        except Exception as e:
            logger.error(f"Error updating session {session_id}: {e}")
            return False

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
        try:
            state = self.get_session(session_id)
            if not state:
                return False

            # Add to history
            state.add_search_to_history(search_data)

            # Keep only recent history
            if len(state.search_history) > self.max_history:
                state.search_history = state.search_history[-self.max_history :]

            # Update session
            return self.update_session(
                session_id,
                search_history=state.search_history,
                current_query=search_data.get("query", ""),
                previous_query=state.current_query,
                current_filters=search_data.get("filters", {}),
                previous_filters=state.current_filters,
            )

        except Exception as e:
            logger.error(f"Error adding search to history: {e}")
            return False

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
        try:
            state = self.get_session(session_id)
            if not state:
                return False

            # Add to refinement history
            state.add_refinement_to_history(refinement_data)

            # Keep only recent history
            if len(state.refinement_history) > self.max_history:
                state.refinement_history = state.refinement_history[-self.max_history :]

            # Update session
            return self.update_session(
                session_id, refinement_history=state.refinement_history
            )

        except Exception as e:
            logger.error(f"Error adding refinement to history: {e}")
            return False

    def cleanup_expired_sessions(self) -> int:
        """
        Clean up expired sessions (called periodically).

        Returns:
            Number of sessions cleaned up
        """
        try:
            # This would be implemented with Redis SCAN for production
            # For now, we rely on Redis TTL
            return 0
        except Exception as e:
            logger.error(f"Error cleaning up expired sessions: {e}")
            return 0

    def get_user_sessions(self, user_id: str) -> List[str]:
        """
        Get all sessions for a user.

        Args:
            user_id: User ID

        Returns:
            List of session IDs
        """
        try:
            user_key = self._get_user_key(user_id)
            sessions = self.redis.smembers(user_key)
            return [
                session.decode("utf-8") if isinstance(session, bytes) else session
                for session in sessions
            ]
        except Exception as e:
            logger.error(f"Error getting user sessions: {e}")
            return []

    def delete_session(self, session_id: str) -> bool:
        """
        Delete a conversation session.

        Args:
            session_id: Session ID

        Returns:
            True if successful, False otherwise
        """
        try:
            session_key = self._get_session_key(session_id)
            return bool(self.redis.delete(session_key))
        except Exception as e:
            logger.error(f"Error deleting session {session_id}: {e}")
            return False
