"""AEGIS Sentinel - User Management Service

CRUD service for platform accounts, password resets, status toggling,
role assignments, and audit logging of user operations.
"""

import datetime
from typing import Dict, List, Tuple, Optional, Any

from config.logger import get_logger
from database.database import db_manager
from services.auth_service import AuthService

logger = get_logger()


class UserService:
    """Enterprise User Management Business Logic Provider."""

    @classmethod
    def get_all_users(cls) -> List[Dict[str, Any]]:
        """Fetch complete list of user accounts with joined role info."""
        rows = db_manager.execute_query(
            """
            SELECT u.id, u.username, u.full_name, u.email, u.status, u.created_at,
                   u.role_id, r.role_name
            FROM users u
            JOIN roles r ON u.role_id = r.id
            ORDER BY u.id ASC
            """
        )
        return [dict(r) for r in rows]

    @classmethod
    def search_users(
        cls,
        query: str = "",
        role_filter: str = "ALL",
        status_filter: str = "ALL"
    ) -> List[Dict[str, Any]]:
        """Filter user records by search keyword, role, and status."""
        all_users = cls.get_all_users()
        filtered = []
        q = query.strip().lower()

        for u in all_users:
            matches_q = (
                not q
                or q in u["username"].lower()
                or q in u["full_name"].lower()
                or q in u["email"].lower()
            )
            matches_role = role_filter == "ALL" or u["role_name"] == role_filter
            matches_status = status_filter == "ALL" or u["status"] == status_filter

            if matches_q and matches_role and matches_status:
                filtered.append(u)

        return filtered

    @classmethod
    def create_user(
        cls,
        username: str,
        full_name: str,
        email: str,
        password: str,
        role_name: str
    ) -> Tuple[bool, str]:
        """Create new user account."""
        username = username.strip()
        full_name = full_name.strip()
        email = email.strip()

        if not username or not full_name or not email or not password:
            return False, "All fields (username, full name, email, password) are required."

        if len(password) < 6:
            return False, "Password must be at least 6 characters long."

        # Check unique username/email
        existing_usr = db_manager.execute_single("SELECT id FROM users WHERE username = ?", (username,))
        if existing_usr:
            return False, f"Username '{username}' is already taken."

        existing_email = db_manager.execute_single("SELECT id FROM users WHERE email = ?", (email,))
        if existing_email:
            return False, f"Email '{email}' is already registered."

        # Find role_id
        role_row = db_manager.execute_single("SELECT id FROM roles WHERE role_name = ?", (role_name,))
        if not role_row:
            return False, f"Invalid role '{role_name}'."

        role_id = role_row["id"]
        password_hash, salt = AuthService.hash_password(password)

        with db_manager.transaction() as cursor:
            cursor.execute(
                """
                INSERT INTO users (username, full_name, email, password_hash, salt, role_id, status)
                VALUES (?, ?, ?, ?, ?, ?, 'ACTIVE')
                """,
                (username, full_name, email, password_hash, salt, role_id)
            )
            cursor.execute(
                "INSERT INTO audit_system (event_type, component, message, severity) VALUES (?, ?, ?, ?)",
                ("USER_CREATE", "USER_MANAGEMENT", f"User '{username}' created with role '{role_name}'.", "INFO")
            )

        logger.info(f"User '{username}' created successfully.")
        return True, f"User '{username}' created successfully."

    @classmethod
    def update_user(
        cls,
        user_id: int,
        full_name: str,
        email: str,
        role_name: str
    ) -> Tuple[bool, str]:
        """Update existing user information and assigned role."""
        full_name = full_name.strip()
        email = email.strip()

        if not full_name or not email:
            return False, "Full name and email are required."

        role_row = db_manager.execute_single("SELECT id FROM roles WHERE role_name = ?", (role_name,))
        if not role_row:
            return False, f"Invalid role '{role_name}'."

        role_id = role_row["id"]

        with db_manager.transaction() as cursor:
            cursor.execute(
                """
                UPDATE users
                SET full_name = ?, email = ?, role_id = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (full_name, email, role_id, user_id)
            )
            cursor.execute(
                "INSERT INTO audit_system (event_type, component, message, severity) VALUES (?, ?, ?, ?)",
                ("USER_UPDATE", "USER_MANAGEMENT", f"User ID {user_id} updated. Role: '{role_name}'.", "INFO")
            )

        logger.info(f"User ID {user_id} updated.")
        return True, "User account updated successfully."

    @classmethod
    def toggle_user_status(cls, user_id: int) -> Tuple[bool, str]:
        """Toggle user account status between ACTIVE and DEACTIVATED."""
        user_row = db_manager.execute_single("SELECT username, status, role_id FROM users WHERE id = ?", (user_id,))
        if not user_row:
            return False, "User not found."

        if user_row["username"] == "admin":
            return False, "The default 'admin' account cannot be deactivated."

        new_status = "DEACTIVATED" if user_row["status"] == "ACTIVE" else "ACTIVE"

        with db_manager.transaction() as cursor:
            cursor.execute("UPDATE users SET status = ? WHERE id = ?", (new_status, user_id))
            cursor.execute(
                "INSERT INTO audit_system (event_type, component, message, severity) VALUES (?, ?, ?, ?)",
                ("USER_STATUS_CHANGE", "USER_MANAGEMENT", f"User '{user_row['username']}' status changed to '{new_status}'.", "WARNING")
            )

        logger.info(f"User '{user_row['username']}' status changed to '{new_status}'.")
        return True, f"User '{user_row['username']}' is now {new_status}."

    @classmethod
    def reset_password(cls, user_id: int, new_password: str) -> Tuple[bool, str]:
        """Reset user password."""
        if len(new_password) < 6:
            return False, "New password must be at least 6 characters long."

        user_row = db_manager.execute_single("SELECT username FROM users WHERE id = ?", (user_id,))
        if not user_row:
            return False, "User not found."

        password_hash, salt = AuthService.hash_password(new_password)

        with db_manager.transaction() as cursor:
            cursor.execute(
                "UPDATE users SET password_hash = ?, salt = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (password_hash, salt, user_id)
            )
            cursor.execute(
                "INSERT INTO audit_system (event_type, component, message, severity) VALUES (?, ?, ?, ?)",
                ("PASSWORD_RESET", "USER_MANAGEMENT", f"Password reset performed for user '{user_row['username']}'.", "WARNING")
            )

        logger.info(f"Password reset for user '{user_row['username']}'.")
        return True, f"Password for '{user_row['username']}' has been reset."
