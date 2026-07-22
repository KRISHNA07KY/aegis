"""AEGIS Sentinel - Database System Schema

Defines and creates foundational system tables (`application_info`, `settings`,
`audit_system`) required for platform operation before feature migration phases.
"""

import datetime
from typing import Dict, Any

from config.constants import APP_NAME, APP_SUBTITLE, APP_VERSION
from config.logger import get_logger
from database.database import db_manager

logger = get_logger()

SYSTEM_SCHEMA_SQL = """
-- Application Information System Table
CREATE TABLE IF NOT EXISTS application_info (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    app_name TEXT NOT NULL,
    subtitle TEXT NOT NULL,
    version TEXT NOT NULL,
    initialized_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'ACTIVE'
);

-- Core Key-Value Settings Storage
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    category TEXT DEFAULT 'GENERAL',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- System Audit Logging Table
CREATE TABLE IF NOT EXISTS audit_system (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT NOT NULL,
    component TEXT NOT NULL,
    message TEXT NOT NULL,
    severity TEXT DEFAULT 'INFO',
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    metadata_json TEXT
);
"""


class SchemaInitializer:
    """System schema manager and bootstrapper."""

    @classmethod
    def initialize_schema(cls) -> None:
        """Create foundational system tables and seed app metadata."""
        logger.info("Initializing system database schema...")
        db_manager.execute_script(SYSTEM_SCHEMA_SQL)
        cls._seed_initial_data()
        logger.info("System database schema ready.")

    @classmethod
    def _seed_initial_data(cls) -> None:
        """Populate initial system records if table is empty."""
        row = db_manager.execute_single("SELECT COUNT(*) as cnt FROM application_info")
        if row and row["cnt"] == 0:
            with db_manager.transaction() as cursor:
                cursor.execute(
                    """
                    INSERT INTO application_info (app_name, subtitle, version, initialized_at, status)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (APP_NAME, APP_SUBTITLE, APP_VERSION, datetime.datetime.now(datetime.timezone.utc).isoformat(), "OPERATIONAL")
                )
                # Seed basic system settings
                cursor.execute("INSERT OR REPLACE INTO settings (key, value, category) VALUES (?, ?, ?)", ("theme", "dark_soc", "APPEARANCE"))
                cursor.execute("INSERT OR REPLACE INTO settings (key, value, category) VALUES (?, ?, ?)", ("log_level", "INFO", "SYSTEM"))
                cursor.execute("INSERT OR REPLACE INTO settings (key, value, category) VALUES (?, ?, ?)", ("phase", "0_foundation", "SYSTEM"))

                # Log bootstrap audit event
                cursor.execute(
                    """
                    INSERT INTO audit_system (event_type, component, message, severity)
                    VALUES (?, ?, ?, ?)
                    """,
                    ("BOOTSTRAP", "DATABASE", "AEGIS Sentinel system schema successfully created and seeded.", "INFO")
                )
