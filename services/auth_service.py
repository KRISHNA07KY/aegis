"""AEGIS Sentinel - Authentication Service

Provides secure credential verification, password hashing with salt, temporary memory
lockout for invalid attempts, login history logging, and audit trail integration.
"""

import datetime
import hashlib
import os
from typing import Dict, Optional, Tuple, Any

from config.logger import get_logger
from database.database import db_manager

logger = get_logger()


class AuthService:
    """Enterprise Authentication & Password Cryptography Engine."""

    # Temporary memory lockout tracking: {username: {"failed_count": int, "locked_until": datetime}}
    _failed_attempts: Dict[str, Dict[str, Any]] = {}
    MAX_FAILED_ATTEMPTS: int = 5
    LOCKOUT_SECONDS: int = 60

    @staticmethod
    def generate_salt() -> str:
        """Generate random 16-byte hex salt string."""
        return os.urandom(16).hex()

    @classmethod
    def hash_password(cls, password: str, salt: Optional[str] = None) -> Tuple[str, str]:
        """Compute SHA-256 hash with salt. Returns (password_hash, salt)."""
        if not salt:
            salt = cls.generate_salt()
        combined = (salt + password).encode("utf-8")
        password_hash = hashlib.sha256(combined).hexdigest()
        return password_hash, salt

    @classmethod
    def verify_password(cls, password: str, stored_hash: str, salt: str) -> bool:
        """Verify candidate password against stored SHA-256 hash and salt."""
        computed_hash, _ = cls.hash_password(password, salt)
        return computed_hash == stored_hash

    @classmethod
    def is_locked_out(cls, username: str) -> Tuple[bool, int]:
        """Check if username is temporarily locked out in memory."""
        record = cls._failed_attempts.get(username)
        if not record:
            return False, 0

        locked_until = record.get("locked_until")
        if locked_until and datetime.datetime.now() < locked_until:
            remaining = int((locked_until - datetime.datetime.now()).total_seconds())
            return True, remaining
        elif locked_until and datetime.datetime.now() >= locked_until:
            # Lockout expired
            cls._failed_attempts.pop(username, None)
            return False, 0

        return False, 0

    @classmethod
    def register_failed_attempt(cls, username: str) -> int:
        """Increment failed attempts count for username."""
        record = cls._failed_attempts.setdefault(username, {"failed_count": 0, "locked_until": None})
        record["failed_count"] += 1

        if record["failed_count"] >= cls.MAX_FAILED_ATTEMPTS:
            record["locked_until"] = datetime.datetime.now() + datetime.timedelta(seconds=cls.LOCKOUT_SECONDS)
            logger.warning(f"Account '{username}' temporarily locked due to {cls.MAX_FAILED_ATTEMPTS} failed attempts.")

        return record["failed_count"]

    @classmethod
    def reset_failed_attempts(cls, username: str) -> None:
        """Reset failed attempt counters on successful login."""
        cls._failed_attempts.pop(username, None)

    @classmethod
    def authenticate_user(
        cls,
        username: str,
        password: str,
        ip_address: str = "127.0.0.1"
    ) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """
        Authenticate user credentials.
        Returns: (success: bool, message: str, user_dict: Optional[Dict])
        """
        username = username.strip()

        if not username or not password:
            return False, "Username and password cannot be empty.", None

        # Check memory lockout
        locked, remaining = cls.is_locked_out(username)
        if locked:
            return False, f"Account locked due to multiple failed attempts. Try again in {remaining} seconds.", None

        # Query user record with join to roles table
        user_row = db_manager.execute_single(
            """
            SELECT u.id, u.username, u.full_name, u.email, u.password_hash, u.salt,
                   u.status, u.role_id, r.role_name
            FROM users u
            JOIN roles r ON u.role_id = r.id
            WHERE u.username = ?
            """,
            (username,)
        )

        if not user_row:
            cls.register_failed_attempt(username)
            logger.warning(f"Authentication failed: Username '{username}' not found.")
            return False, "Invalid username or password.", None

        if user_row["status"] != "ACTIVE":
            logger.warning(f"Authentication failed: User '{username}' is deactivated.")
            return False, "User account is deactivated. Contact Administrator.", None

        # Verify password
        if not cls.verify_password(password, user_row["password_hash"], user_row["salt"]):
            attempts = cls.register_failed_attempt(username)
            # Log failed attempt to history
            with db_manager.transaction() as cursor:
                cursor.execute(
                    "INSERT INTO login_history (user_id, ip_address, status) VALUES (?, ?, ?)",
                    (user_row["id"], ip_address, "FAILED")
                )
                cursor.execute(
                    "INSERT INTO audit_system (event_type, component, message, severity) VALUES (?, ?, ?, ?)",
                    ("AUTH_FAILURE", "AUTHENTICATION", f"Failed password attempt for user '{username}' ({attempts}/{cls.MAX_FAILED_ATTEMPTS}).", "WARNING")
                )
            return False, f"Invalid username or password. (Attempt {attempts}/{cls.MAX_FAILED_ATTEMPTS})", None

        # Successful Login
        cls.reset_failed_attempts(username)

        with db_manager.transaction() as cursor:
            cursor.execute(
                "INSERT INTO login_history (user_id, ip_address, status) VALUES (?, ?, ?)",
                (user_row["id"], ip_address, "SUCCESS")
            )
            cursor.execute(
                "INSERT INTO audit_system (event_type, component, message, severity) VALUES (?, ?, ?, ?)",
                ("LOGIN", "AUTHENTICATION", f"User '{username}' ({user_row['role_name']}) authenticated successfully.", "INFO")
            )

        user_dict = {
            "id": user_row["id"],
            "username": user_row["username"],
            "full_name": user_row["full_name"],
            "email": user_row["email"],
            "role_id": user_row["role_id"],
            "role": user_row["role_name"],
            "status": user_row["status"],
        }

        logger.info(f"User '{username}' logged in successfully as {user_dict['role']}.")
        return True, "Authentication successful.", user_dict
