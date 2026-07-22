"""AEGIS Sentinel ETL - Import Statistics Engine

Computes and stores dataset import statistics: row counts, rejected counts,
duplicate percentages, missing-value summaries, duration tracking, and
file size metadata. Statistics are persisted to dataset_metadata table.
"""

import datetime
from typing import Any, Dict, List, Optional

from config.logger import get_logger
from database.database import db_manager

logger = get_logger()


class ImportStatistics:
    """Computes, formats, and persists import operation statistics."""

    @classmethod
    def get_dataset_statistics(cls, dataset_key: str) -> Dict[str, Any]:
        """Fetch stored statistics for a dataset from dataset_metadata."""
        row = db_manager.execute_single(
            "SELECT * FROM dataset_metadata WHERE dataset_key = ?",
            (dataset_key,)
        )
        if not row:
            return {}
        return dict(row)

    @classmethod
    def get_all_statistics(cls) -> List[Dict[str, Any]]:
        """Return statistics for all imported datasets."""
        rows = db_manager.execute_query(
            "SELECT * FROM dataset_metadata ORDER BY imported_at DESC"
        )
        return [dict(r) for r in rows]

    @classmethod
    def get_table_row_counts(cls) -> Dict[str, int]:
        """Return row counts for all intelligence tables."""
        tables = [
            "messages", "emails", "urls", "transactions", "accounts",
            "devices", "ip_addresses", "graph_entities", "graph_relationships",
            "crime_locations", "currency_images", "network_traffic",
        ]
        counts = {}
        for tbl in tables:
            try:
                row = db_manager.execute_single(f"SELECT COUNT(*) as cnt FROM {tbl}")
                counts[tbl] = row["cnt"] if row else 0
            except Exception:
                counts[tbl] = 0
        return counts

    @classmethod
    def upsert_dataset_metadata(
        cls,
        dataset_key: str,
        dataset_name: str,
        source: str,
        license_str: str,
        description: str,
        file_path: str,
        file_size_bytes: int,
        total_records: int,
        imported_records: int,
        rejected_records: int,
        duplicate_records: int,
        status: str,
    ) -> None:
        """Insert or update dataset_metadata entry after an import."""
        with db_manager.transaction() as cursor:
            cursor.execute(
                """
                INSERT INTO dataset_metadata
                  (dataset_key, dataset_name, source, license, description, file_path,
                   file_size_bytes, total_records, imported_records, rejected_records,
                   duplicate_records, status, imported_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(dataset_key) DO UPDATE SET
                  file_path=excluded.file_path,
                  file_size_bytes=excluded.file_size_bytes,
                  total_records=excluded.total_records,
                  imported_records=excluded.imported_records,
                  rejected_records=excluded.rejected_records,
                  duplicate_records=excluded.duplicate_records,
                  status=excluded.status,
                  imported_at=excluded.imported_at
                """,
                (
                    dataset_key, dataset_name, source, license_str, description,
                    file_path, file_size_bytes, total_records, imported_records,
                    rejected_records, duplicate_records, status,
                )
            )

    @classmethod
    def log_import_event(
        cls,
        dataset_key: str,
        operation: str,
        status: str,
        message: str,
        records_processed: int = 0,
        records_rejected: int = 0,
        duration_seconds: float = 0.0,
        performed_by: str = "system",
    ) -> None:
        """Append a log entry to dataset_import_logs."""
        with db_manager.transaction() as cursor:
            cursor.execute(
                """
                INSERT INTO dataset_import_logs
                  (dataset_key, operation, status, message, records_processed,
                   records_rejected, duration_seconds, performed_by)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    dataset_key, operation, status, message,
                    records_processed, records_rejected,
                    duration_seconds, performed_by,
                )
            )

    @classmethod
    def get_import_history(cls, dataset_key: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Retrieve import log entries, optionally filtered by dataset_key."""
        if dataset_key:
            rows = db_manager.execute_query(
                "SELECT * FROM dataset_import_logs WHERE dataset_key = ? ORDER BY timestamp DESC LIMIT ?",
                (dataset_key, limit)
            )
        else:
            rows = db_manager.execute_query(
                "SELECT * FROM dataset_import_logs ORDER BY timestamp DESC LIMIT ?",
                (limit,)
            )
        return [dict(r) for r in rows]

    @classmethod
    def delete_dataset_records(cls, dataset_key: str) -> int:
        """
        Delete all imported records for a dataset from all intelligence tables.
        Returns total rows deleted.
        """
        tables = [
            "messages", "emails", "urls", "transactions", "accounts",
            "devices", "ip_addresses", "graph_entities", "graph_relationships",
            "crime_locations", "currency_images", "network_traffic",
        ]
        total = 0
        for tbl in tables:
            try:
                with db_manager.transaction() as cursor:
                    cursor.execute(f"DELETE FROM {tbl} WHERE dataset_key = ?", (dataset_key,))
                    total += cursor.rowcount
            except Exception as e:
                logger.error(f"Error deleting from '{tbl}' for dataset_key='{dataset_key}': {e}")

        # Update metadata status
        with db_manager.transaction() as cursor:
            cursor.execute(
                "UPDATE dataset_metadata SET status='DELETED', imported_records=0 WHERE dataset_key=?",
                (dataset_key,)
            )

        logger.info(f"Deleted {total} records for dataset '{dataset_key}'.")
        return total

    @classmethod
    def format_statistics_display(cls, stats: Dict[str, Any]) -> str:
        """Format dataset statistics as a human-readable summary string."""
        if not stats:
            return "No statistics available."
        lines = [
            f"Dataset: {stats.get('dataset_name', 'Unknown')}",
            f"Status: {stats.get('status', 'N/A')}",
            f"File Size: {round(stats.get('file_size_bytes', 0) / 1024 / 1024, 2)} MB",
            f"Total Records: {stats.get('total_records', 0):,}",
            f"Imported: {stats.get('imported_records', 0):,}",
            f"Rejected: {stats.get('rejected_records', 0):,}",
            f"Duplicates: {stats.get('duplicate_records', 0):,}",
            f"Last Imported: {stats.get('imported_at', 'N/A')}",
        ]
        return "\n".join(lines)
