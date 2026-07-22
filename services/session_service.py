"""AEGIS Sentinel - Session Management Service

Tracks active user sessions, login/logout lifecycle timestamps, session UUIDs,
and provides singleton state access for the current user profile.
"""

import datetime
from typing import Dict, Optional, Any
import uuid

from config.logger import get_logger
from database.database import db_manager

logger = get_logger()


class SessionService:
    """Singleton Active Session State & Persistence Engine."""

    _instance: Optional["SessionService"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SessionService, cls).__new__(cls)
            cls._instance._current_session: Optional[Dict[str, Any]] = None
            cls._instance._current_user: Optional[Dict[str, Any]] = None
        return cls._instance

    def create_session(self, user_dict: Dict[str, Any]) -> Dict[str, Any]:
        """Initialize active session for authenticated user."""
        session_id = str(uuid.uuid4())
        login_time = datetime.datetime.now()

        with db_manager.transaction() as cursor:
            cursor.execute(
                """
                INSERT INTO user_sessions (session_id, user_id, login_time, status)
                VALUES (?, ?, ?, ?)
                """,
                (session_id, user_dict["id"], login_time.isoformat(), "ACTIVE")
            )

        self._current_user = user_dict
        self._current_session = {
            "session_id": session_id,
            "user_id": user_dict["id"],
            "username": user_dict["username"],
            "role": user_dict["role"],
            "login_time": login_time,
        }

        logger.info(f"Session '{session_id[:8]}...' created for user '{user_dict['username']}'.")
        return self._current_session

    def close_session(self) -> None:
        """Close current active user session."""
        if self._current_session:
            session_id = self._current_session["session_id"]
            username = self._current_session["username"]
            logout_time = datetime.datetime.now()

            with db_manager.transaction() as cursor:
                cursor.execute(
                    """
                    UPDATE user_sessions
                    SET logout_time = ?, status = 'CLOSED'
                    WHERE session_id = ?
                    """,
                    (logout_time.isoformat(), session_id)
                )
                cursor.execute(
                    "INSERT INTO audit_system (event_type, component, message, severity) VALUES (?, ?, ?, ?)",
                    ("LOGOUT", "AUTHENTICATION", f"User '{username}' session closed.", "INFO")
                )

            logger.info(f"Session closed for user '{username}'.")
            self._current_session = None
            self._current_user = None

    def get_current_session(self) -> Optional[Dict[str, Any]]:
        """Retrieve active session metadata."""
        return self._current_session

    def get_current_user(self) -> Optional[Dict[str, Any]]:
        """Retrieve authenticated active user profile."""
        return self._current_user

    def is_authenticated(self) -> bool:
        """Check if a user is currently authenticated."""
        return self._current_session is not None and self._current_user is not None


# Global session manager accessor
session_service = SessionService()
