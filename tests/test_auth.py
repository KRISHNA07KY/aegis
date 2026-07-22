"""AEGIS Sentinel - Authentication & User Management Unit Tests."""

import os
import sys
import unittest
from PySide6.QtWidgets import QApplication

from database.database import db_manager
from database.migrations import MigrationRunner
from database.schema import SchemaInitializer
from services.auth_service import AuthService
from services.permission_service import PermissionService
from services.session_service import SessionService, session_service
from services.user_service import UserService


class TestAuthAndUserManagement(unittest.TestCase):
    """Test suite for Phase 1 Authentication, RBAC, Sessions, and User CRUD."""

    @classmethod
    def setUpClass(cls):
        os.environ["QT_QPA_PLATFORM"] = "offscreen"
        if not QApplication.instance():
            cls.app = QApplication(sys.argv)
        else:
            cls.app = QApplication.instance()

        SchemaInitializer.initialize_schema()
        MigrationRunner.run_migrations()

    def test_auth_tables_created(self):
        rows = db_manager.execute_query("SELECT name FROM sqlite_master WHERE type='table'")
        table_names = [r["name"] for r in rows]
        for tbl in ["users", "roles", "permissions", "role_permissions", "user_sessions", "login_history"]:
            self.assertIn(tbl, table_names)

    def test_password_hashing(self):
        p_hash, salt = AuthService.hash_password("Secret123")
        self.assertTrue(AuthService.verify_password("Secret123", p_hash, salt))
        self.assertFalse(AuthService.verify_password("WrongPass", p_hash, salt))

    def test_default_admin_authentication(self):
        success, msg, user = AuthService.authenticate_user("admin", "Admin@123")
        self.assertTrue(success)
        self.assertIsNotNone(user)
        self.assertEqual(user["username"], "admin")
        self.assertEqual(user["role"], "Administrator")

    def test_failed_login_and_lockout(self):
        # Authenticate with invalid password multiple times
        username = "fake_user_test"
        for _ in range(5):
            AuthService.authenticate_user(username, "badpass")

        locked, remaining = AuthService.is_locked_out(username)
        self.assertTrue(locked)
        self.assertGreater(remaining, 0)
        AuthService.reset_failed_attempts(username)

    def test_session_lifecycle(self):
        success, msg, user = AuthService.authenticate_user("admin", "Admin@123")
        self.assertTrue(success)

        session = session_service.create_session(user)
        self.assertTrue(session_service.is_authenticated())
        self.assertEqual(session_service.get_current_user()["username"], "admin")

        session_service.close_session()
        self.assertFalse(session_service.is_authenticated())

    def test_user_crud_and_status(self):
        import uuid
        uname = f"test_inv_{uuid.uuid4().hex[:6]}"
        email = f"{uname}@sentinel.gov"

        # Create User
        success, msg = UserService.create_user(
            uname, "Investigator One", email, "Pass123!", "Investigator"
        )
        self.assertTrue(success, msg)

        users = UserService.get_all_users()
        usernames = [u["username"] for u in users]
        self.assertIn(uname, usernames)

        # Retrieve created user id
        u_dict = [u for u in users if u["username"] == uname][0]

        # Update User
        s_upd, m_upd = UserService.update_user(u_dict["id"], "Investigator Updated", f"{uname}_new@sentinel.gov", "Investigator")
        self.assertTrue(s_upd)

        # Reset Password
        s_rst, m_rst = UserService.reset_password(u_dict["id"], "NewPass456!")
        self.assertTrue(s_rst)

        # Deactivate
        s_tog, m_tog = UserService.toggle_user_status(u_dict["id"])
        self.assertTrue(s_tog)
        self.assertIn("DEACTIVATED", m_tog)

    def test_rbac_permissions(self):
        admin_mods = PermissionService.get_allowed_modules_for_role("Administrator")
        inv_mods = PermissionService.get_allowed_modules_for_role("Investigator")
        viewer_mods = PermissionService.get_allowed_modules_for_role("Viewer")

        self.assertIn("user_management", admin_mods)
        self.assertNotIn("user_management", inv_mods)
        self.assertNotIn("user_management", viewer_mods)
        self.assertIn("complaints", inv_mods)
        self.assertNotIn("complaints", viewer_mods)


if __name__ == "__main__":
    unittest.main()
