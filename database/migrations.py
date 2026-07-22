"""AEGIS Sentinel - Database Migration Engine

Version tracking and automated execution of schema migrations across application development phases.
Phase 1 Migration adds Authentication, RBAC, User Management, Sessions, and Login Audit tables.
Phase 2 Migration adds Dataset Integration ETL schema tables.
"""

import hashlib
from typing import List, Tuple

from config.logger import get_logger
from database.database import db_manager
from database.phase2_migration import PHASE_2_MIGRATION
from database.phase3_migration import PHASE_3_MIGRATION

logger = get_logger()

MIGRATION_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS schema_migrations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    version TEXT UNIQUE NOT NULL,
    description TEXT NOT NULL,
    applied_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""

# Initial baseline migration for Phase 0
PHASE_0_MIGRATION: Tuple[str, str, str] = (
    "v0.1.0_foundation",
    "Initial Phase 0 Foundation Schema",
    "SELECT 1;"
)

# Phase 1 Authentication & User Management Migration
SALT_DEFAULT = "AEGIS_SALT_2026"
ADMIN_PASSWORD_HASH = hashlib.sha256((SALT_DEFAULT + "Admin@123").encode("utf-8")).hexdigest()

PHASE_1_MIGRATION_SQL = f"""
-- Roles Table
CREATE TABLE IF NOT EXISTS roles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_name TEXT UNIQUE NOT NULL,
    description TEXT NOT NULL
);

-- Permissions Table
CREATE TABLE IF NOT EXISTS permissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    permission_name TEXT UNIQUE NOT NULL,
    description TEXT NOT NULL
);

-- Role-Permissions Junction Table
CREATE TABLE IF NOT EXISTS role_permissions (
    role_id INTEGER NOT NULL,
    permission_id INTEGER NOT NULL,
    PRIMARY KEY (role_id, permission_id),
    FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE CASCADE,
    FOREIGN KEY (permission_id) REFERENCES permissions(id) ON DELETE CASCADE
);

-- Users Table
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    role_id INTEGER NOT NULL,
    status TEXT DEFAULT 'ACTIVE',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (role_id) REFERENCES roles(id)
);

-- User Active Sessions Table
CREATE TABLE IF NOT EXISTS user_sessions (
    session_id TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL,
    login_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    logout_time DATETIME,
    status TEXT DEFAULT 'ACTIVE',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Login History Audit Table
CREATE TABLE IF NOT EXISTS login_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    login_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    logout_time DATETIME,
    ip_address TEXT DEFAULT '127.0.0.1',
    status TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Seed Default Roles
INSERT OR IGNORE INTO roles (id, role_name, description) VALUES
(1, 'Administrator', 'Full system control, user management, and security administration'),
(2, 'Investigator', 'Access to complaints, case management, network analysis, and reports'),
(3, 'Analyst', 'Access to dashboard, fraud threat intelligence, and reports'),
(4, 'Viewer', 'Read-only access to dashboard and briefings');

-- Seed Default Permissions
INSERT OR IGNORE INTO permissions (id, permission_name, description) VALUES
(1, 'module:dashboard', 'Access Executive Dashboard'),
(2, 'module:investigations', 'Access Investigation Case Management'),
(3, 'module:complaints', 'Access Complaints Registry'),
(4, 'module:fraud_network', 'Access Fraud Network Graph Intelligence'),
(5, 'module:money_mule', 'Access Money Mule Detection'),
(6, 'module:counterfeit', 'Access Counterfeit OCR Vision'),
(7, 'module:geocrime', 'Access GeoCrime Spatial Map'),
(8, 'module:reports', 'Access Reports and Briefings'),
(9, 'module:user_management', 'Access User Administration Console'),
(10, 'module:audit_logs', 'Access System Audit & Logs'),
(11, 'module:settings', 'Access Platform Settings');

-- Seed Default Administrator User (username: admin, password: Admin@123)
INSERT OR IGNORE INTO users (id, username, full_name, email, password_hash, salt, role_id, status) VALUES
(1, 'admin', 'System Administrator', 'admin@sentinel.publicsafety.gov', '{ADMIN_PASSWORD_HASH}', '{SALT_DEFAULT}', 1, 'ACTIVE');
"""

PHASE_1_MIGRATION: Tuple[str, str, str] = (
    "v0.2.0_authentication",
    "Phase 1 Authentication, RBAC, User Management, Sessions & Login History",
    PHASE_1_MIGRATION_SQL
)


class MigrationRunner:
    """Manages database schema migration history and incremental updates."""

    @classmethod
    def run_migrations(cls) -> None:
        """Run pending migrations safely."""
        logger.info("Verifying database schema migrations...")
        db_manager.execute_script(MIGRATION_TABLE_SQL)

        applied = cls._get_applied_migrations()

        migrations = [PHASE_0_MIGRATION, PHASE_1_MIGRATION, PHASE_2_MIGRATION, PHASE_3_MIGRATION]

        for version, desc, sql in migrations:
            if version not in applied:
                logger.info(f"Applying migration: {version} ({desc})")
                with db_manager.transaction() as cursor:
                    cursor.executescript(sql)
                    cursor.execute(
                        "INSERT INTO schema_migrations (version, description) VALUES (?, ?)",
                        (version, desc)
                    )
                logger.info(f"Migration {version} applied successfully.")
            else:
                logger.debug(f"Migration {version} already applied.")

    @classmethod
    def _get_applied_migrations(cls) -> List[str]:
        """Fetch list of applied migration versions."""
        rows = db_manager.execute_query("SELECT version FROM schema_migrations ORDER BY id ASC")
        return [row["version"] for row in rows]
