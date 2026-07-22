"""AEGIS Sentinel - Database Engine Unit Tests."""

import unittest
from database.database import db_manager
from database.migrations import MigrationRunner
from database.schema import SchemaInitializer


class TestDatabase(unittest.TestCase):
    """Test suite for SQLite schema creation, query execution, and migrations."""

    @classmethod
    def setUpClass(cls):
        SchemaInitializer.initialize_schema()
        MigrationRunner.run_migrations()

    def test_tables_created(self):
        rows = db_manager.execute_query(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
        table_names = [r["name"] for r in rows]
        self.assertIn("application_info", table_names)
        self.assertIn("settings", table_names)
        self.assertIn("audit_system", table_names)
        self.assertIn("schema_migrations", table_names)

    def test_application_info_seeded(self):
        row = db_manager.execute_single("SELECT * FROM application_info LIMIT 1")
        self.assertIsNotNone(row)
        self.assertEqual(row["app_name"], "AEGIS Sentinel")

    def test_audit_logging(self):
        rows = db_manager.execute_query("SELECT * FROM audit_system")
        self.assertGreater(len(rows), 0)


if __name__ == "__main__":
    unittest.main()
