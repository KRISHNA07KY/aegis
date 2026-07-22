"""AEGIS Sentinel - Database Engine Manager

Thread-safe SQLite database connection manager using Python context managers,
pragma enforcement, and transaction safety.
"""

from contextlib import contextmanager
from pathlib import Path
import sqlite3
from typing import Generator, List, Tuple, Any, Optional

from config.logger import get_logger
from config.settings import settings

logger = get_logger()


class DatabaseManager:
    """Singleton SQLite Connection Engine & Query Executor."""

    _instance: Optional["DatabaseManager"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
            cls._instance._db_path = settings.database.db_path
            cls._instance._ensure_db_dir()
        return cls._instance

    def _ensure_db_dir(self) -> None:
        """Ensure parent directory for SQLite file exists."""
        self._db_path.parent.mkdir(parents=True, exist_ok=True)

    @property
    def db_path(self) -> Path:
        return self._db_path

    def get_connection(self) -> sqlite3.Connection:
        """Create and configure a thread-safe SQLite connection."""
        conn = sqlite3.connect(
            str(self._db_path),
            timeout=settings.database.timeout_seconds,
            check_same_thread=False
        )
        conn.row_factory = sqlite3.Row
        # Enable WAL mode for concurrency and foreign keys
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
        return conn

    @contextmanager
    def transaction(self) -> Generator[sqlite3.Cursor, None, None]:
        """Context manager providing atomicity for database writes."""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            yield cursor
            conn.commit()
        except Exception as err:
            conn.rollback()
            logger.error(f"Database transaction error: {err}")
            raise err
        finally:
            conn.close()

    def execute_query(self, query: str, params: Tuple = ()) -> List[sqlite3.Row]:
        """Execute a read-only SELECT query and return rows."""
        with self.transaction() as cursor:
            cursor.execute(query, params)
            return cursor.fetchall()

    def execute_single(self, query: str, params: Tuple = ()) -> Optional[sqlite3.Row]:
        """Execute a query expecting a single row return."""
        with self.transaction() as cursor:
            cursor.execute(query, params)
            return cursor.fetchone()

    def execute_script(self, script_sql: str) -> None:
        """Execute multi-statement DDL/DML script safely."""
        conn = self.get_connection()
        try:
            conn.executescript(script_sql)
            conn.commit()
        except Exception as err:
            conn.rollback()
            logger.error(f"Script execution failure: {err}")
            raise err
        finally:
            conn.close()


# Global database instance
db_manager = DatabaseManager()
