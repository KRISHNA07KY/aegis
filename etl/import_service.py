"""AEGIS Sentinel ETL - Import Orchestration Service

Coordinates the full ETL pipeline for a single dataset:
Load → Validate → Clean → Normalize → Schema-Map → Persist → Log.
Runs the pipeline in a QThread worker to prevent UI blocking.
"""

import datetime
import time
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from PySide6.QtCore import QObject, QRunnable, Signal, QThreadPool

from config.logger import get_logger
from etl.cleaner import DataCleaner
from etl.csv_loader import FileLoader, ImageDirectoryLoader
from etl.dataset_manager import DatasetDefinition, DatasetManager
from etl.normalizer import DataNormalizer
from etl.schema_mapper import SchemaMapper
from etl.statistics import ImportStatistics
from etl.validator import DataValidator

logger = get_logger()


class ImportSignals(QObject):
    """Qt signals emitted by the background import worker."""

    started = Signal(str)                  # dataset_key
    progress = Signal(str, int)            # dataset_key, percent (0–100)
    status_message = Signal(str, str)      # dataset_key, message
    completed = Signal(str, dict)          # dataset_key, result_stats dict
    failed = Signal(str, str)              # dataset_key, error message


class ImportWorker(QRunnable):
    """Background import runnable — dispatched via QThreadPool."""

    def __init__(
        self,
        dataset_key: str,
        file_path: str,
        definition: DatasetDefinition,
        performed_by: str = "admin",
    ):
        super().__init__()
        self.dataset_key = dataset_key
        self.file_path = file_path
        self.definition = definition
        self.performed_by = performed_by
        self.signals = ImportSignals()

    def run(self) -> None:
        """Execute full ETL pipeline for the assigned dataset."""
        key = self.dataset_key
        defn = self.definition
        path = self.file_path
        start_time = time.monotonic()

        self.signals.started.emit(key)
        self.signals.status_message.emit(key, "Starting import pipeline...")

        ImportStatistics.log_import_event(
            key, "IMPORT_START", "RUNNING", f"Import initiated for '{defn.name}'.",
            performed_by=self.performed_by
        )

        try:
            # ── STEP 1: Load File ──────────────────────────────────────────
            self.signals.progress.emit(key, 10)
            self.signals.status_message.emit(key, "Loading file...")

            p = Path(path)
            is_image_dir = p.is_dir()

            if is_image_dir:
                df, load_msg = ImageDirectoryLoader.load_directory(path)
            else:
                df, load_msg = FileLoader.load(path)

            if df is None:
                self._fail(key, defn, f"File load failed: {load_msg}", start_time)
                return

            total_rows = len(df)
            self.signals.status_message.emit(key, f"Loaded {total_rows:,} rows.")

            # ── STEP 2: Validate ───────────────────────────────────────────
            self.signals.progress.emit(key, 25)
            self.signals.status_message.emit(key, "Validating dataset structure...")

            report = DataValidator.validate(df, defn)
            if not report.is_valid:
                self._fail(key, defn, f"Validation failed: {'; '.join(report.errors)}", start_time)
                return

            self.signals.status_message.emit(key, f"Validation passed. Warnings: {len(report.warnings)}")

            # ── STEP 3: Clean ──────────────────────────────────────────────
            self.signals.progress.emit(key, 45)
            self.signals.status_message.emit(key, "Applying data cleaning transformations...")

            cleaned_df, clean_stats = DataCleaner.clean(df, defn)
            duplicates_removed = clean_stats["duplicates_removed"]

            # ── STEP 4: Normalize ──────────────────────────────────────────
            self.signals.progress.emit(key, 65)
            self.signals.status_message.emit(key, "Normalizing to unified schema...")

            records = DataNormalizer.normalize(cleaned_df, defn, key)
            if not records:
                self._fail(key, defn, "Normalizer produced zero records.", start_time)
                return

            # ── STEP 5: Insert into SQLite ────────────────────────────────
            self.signals.progress.emit(key, 80)
            self.signals.status_message.emit(key, f"Inserting {len(records):,} records into database...")

            inserted, rejected = SchemaMapper.insert_records(records, defn.target_table)

            # Special handling: Elliptic edges (secondary file)
            if key == "elliptic_bitcoin" and not is_image_dir:
                # Attempt to load edges CSV from same directory
                edges_path = p.parent / "elliptic_txs_edgelist.csv"
                if edges_path.exists():
                    edges_df, _ = FileLoader.load(str(edges_path))
                    if edges_df is not None:
                        e_ins, e_rej = SchemaMapper.insert_graph_relationships(edges_df, key)
                        inserted += e_ins
                        rejected += e_rej

            # ── STEP 6: Persist Metadata & Logs ──────────────────────────
            self.signals.progress.emit(key, 95)

            duration = time.monotonic() - start_time
            file_size = p.stat().st_size if p.is_file() else 0

            ImportStatistics.upsert_dataset_metadata(
                dataset_key=key,
                dataset_name=defn.name,
                source=defn.source,
                license_str=defn.license,
                description=defn.description,
                file_path=str(path),
                file_size_bytes=file_size,
                total_records=total_rows,
                imported_records=inserted,
                rejected_records=rejected,
                duplicate_records=duplicates_removed,
                status="COMPLETED",
            )

            ImportStatistics.log_import_event(
                key, "IMPORT_COMPLETE", "SUCCESS",
                f"Imported {inserted:,} records ({rejected:,} rejected) in {duration:.1f}s.",
                records_processed=inserted,
                records_rejected=rejected,
                duration_seconds=round(duration, 2),
                performed_by=self.performed_by,
            )

            # Audit
            from database.database import db_manager
            with db_manager.transaction() as cur:
                cur.execute(
                    "INSERT INTO audit_system (event_type, component, message, severity) VALUES (?,?,?,?)",
                    ("DATASET_IMPORT", "ETL",
                     f"Dataset '{key}' imported: {inserted:,} records in {duration:.1f}s.", "INFO")
                )

            result = {
                "inserted": inserted,
                "rejected": rejected,
                "duplicates": duplicates_removed,
                "duration_seconds": round(duration, 2),
                "total_rows": total_rows,
            }

            self.signals.progress.emit(key, 100)
            self.signals.status_message.emit(
                key, f"✅ Import complete: {inserted:,} records in {duration:.1f}s"
            )
            self.signals.completed.emit(key, result)

        except Exception as exc:
            logger.exception(f"Import pipeline exception for '{key}': {exc}")
            self._fail(key, defn, str(exc), start_time)

    def _fail(
        self,
        key: str,
        defn: DatasetDefinition,
        reason: str,
        start_time: float,
    ) -> None:
        duration = time.monotonic() - start_time
        ImportStatistics.log_import_event(
            key, "IMPORT_FAIL", "FAILED", reason,
            duration_seconds=round(duration, 2),
            performed_by=self.performed_by,
        )
        ImportStatistics.upsert_dataset_metadata(
            dataset_key=key, dataset_name=defn.name, source=defn.source,
            license_str=defn.license, description=defn.description,
            file_path="", file_size_bytes=0,
            total_records=0, imported_records=0,
            rejected_records=0, duplicate_records=0,
            status="FAILED",
        )
        self.signals.failed.emit(key, reason)
        self.signals.progress.emit(key, 0)


class ImportService:
    """High-level import coordinator managing worker threads via QThreadPool."""

    _pool: Optional[QThreadPool] = None

    @classmethod
    def _get_pool(cls) -> QThreadPool:
        if cls._pool is None:
            cls._pool = QThreadPool.globalInstance()
            cls._pool.setMaxThreadCount(2)
        return cls._pool

    @classmethod
    def start_import(
        cls,
        dataset_key: str,
        file_path: str,
        performed_by: str = "admin",
    ) -> Optional[ImportSignals]:
        """
        Validate inputs, create an ImportWorker, submit to thread pool.
        Returns ImportSignals for the caller to connect to, or None on error.
        """
        defn = DatasetManager.get_definition(dataset_key)
        if not defn:
            logger.error(f"Dataset key '{dataset_key}' not found.")
            return None

        p = Path(file_path)
        if not p.exists():
            logger.error(f"File/directory not found: {file_path}")
            return None

        # Extension check (skip for image directories)
        if p.is_file():
            valid, msg = DatasetManager.validate_file_extension(file_path, dataset_key)
            if not valid:
                logger.error(msg)
                return None

        worker = ImportWorker(dataset_key, file_path, defn, performed_by)
        cls._get_pool().start(worker)
        logger.info(f"Import worker submitted for '{dataset_key}'.")
        return worker.signals
