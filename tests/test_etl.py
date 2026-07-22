"""AEGIS Sentinel - Phase 2 ETL Unit & Integration Tests

Comprehensive test suite verifying dataset definitions, file loading, cleaning,
validation, normalisation, database persistence, and statistics logging.
"""

from pathlib import Path
import os
import tempfile
import pytest

from database.database import db_manager
from database.migrations import MigrationRunner
from etl.cleaner import DataCleaner
from etl.csv_loader import FileLoader, ImageDirectoryLoader
from etl.dataset_manager import DatasetManager, DATASET_REGISTRY
from etl.import_service import ImportWorker
from etl.normalizer import DataNormalizer
from etl.schema_mapper import SchemaMapper
from etl.statistics import ImportStatistics
from etl.validator import DataValidator


@pytest.fixture(scope="module", autouse=True)
def setup_database():
    """Ensure migrations (including Phase 2 schema) are applied before tests."""
    MigrationRunner.run_migrations()
    yield


@pytest.fixture
def sample_datasets_dir():
    return Path(__file__).resolve().parent.parent / "sample_data" / "datasets"


class TestDatasetManager:
    """Test dataset registry metadata and detection functions."""

    def test_registry_contains_all_11_datasets(self):
        definitions = DatasetManager.get_all_definitions()
        assert len(definitions) == 11, "Must have exactly 11 registered dataset definitions."
        keys = {d.key for d in definitions}
        expected = {
            "sms_spam", "nazario_phishing", "phishing_websites", "ieee_fraud",
            "creditcard_fraud", "elliptic_bitcoin", "cicids2017",
            "indian_currency", "ncrb_crime", "ogd_india", "fraud_handbook"
        }
        assert keys == expected

    def test_get_definition_valid(self):
        defn = DatasetManager.get_definition("sms_spam")
        assert defn is not None
        assert defn.target_table == "messages"
        assert defn.required_columns == ["v1", "v2"]

    def test_get_definition_invalid(self):
        assert DatasetManager.get_definition("unknown_key") is None

    def test_detect_dataset_from_file(self):
        defn = DatasetManager.detect_dataset_from_file("C:/data/sms_spam_corpus.csv")
        assert defn is not None
        assert defn.key == "sms_spam"

        defn2 = DatasetManager.detect_dataset_from_file("C:/data/creditcard_transactions.csv")
        assert defn2 is not None
        assert defn2.key == "creditcard_fraud"

    def test_validate_file_extension(self):
        valid, _ = DatasetManager.validate_file_extension("test.csv", "sms_spam")
        assert valid is True

        invalid, msg = DatasetManager.validate_file_extension("test.mp4", "sms_spam")
        assert invalid is False
        assert "Unsupported" in msg


class TestFileLoader:
    """Test multi-format file loader."""

    def test_load_sample_csv(self, sample_datasets_dir):
        path = sample_datasets_dir / "sms_spam.csv"
        df, msg = FileLoader.load(str(path))
        assert df is not None
        assert len(df) >= 5
        assert "v1" in df.columns
        assert "v2" in df.columns

    def test_load_nonexistent_file(self):
        df, msg = FileLoader.load("non_existent_file_12345.csv")
        assert df is None
        assert "not found" in msg.lower()


class TestDataCleanerAndValidator:
    """Test data cleaning and validation logic."""

    def test_cleaner_removes_duplicates_and_empty(self):
        import pandas as pd
        defn = DatasetManager.get_definition("sms_spam")
        data = {
            "v1": ["ham ", "spam", "ham ", None],
            "v2": ["Hello world ", " Win $100 ", "Hello world ", None],
        }
        df = pd.DataFrame(data)
        cleaned_df, stats = DataCleaner.clean(df, defn)
        assert len(cleaned_df) == 2
        assert stats["duplicates_removed"] == 1
        assert stats["empty_removed"] == 1

    def test_validator_detects_missing_required_columns(self):
        import pandas as pd
        defn = DatasetManager.get_definition("sms_spam")
        data = {"wrong_col": ["a", "b"]}
        df = pd.DataFrame(data)
        report = DataValidator.validate(df, defn)
        assert report.is_valid is False
        assert len(report.errors) > 0


class TestDataNormalizerAndSchemaMapper:
    """Test normalisation and database insertion into SQLite tables."""

    def test_normalize_and_insert_sms_spam(self, sample_datasets_dir):
        ImportStatistics.delete_dataset_records("sms_spam")
        path = sample_datasets_dir / "sms_spam.csv"
        defn = DatasetManager.get_definition("sms_spam")
        df, _ = FileLoader.load(str(path))
        cleaned_df, _ = DataCleaner.clean(df, defn)
        records = DataNormalizer.normalize(cleaned_df, defn, "sms_spam")

        assert len(records) > 0
        assert records[0]["dataset_key"] == "sms_spam"
        assert "content" in records[0]

        inserted, rejected = SchemaMapper.insert_records(records, "messages")
        assert inserted > 0
        assert rejected == 0

        # Query database to verify rows exist
        rows = db_manager.execute_query("SELECT * FROM messages WHERE dataset_key = 'sms_spam'")
        assert len(rows) == inserted

    def test_normalize_and_insert_ncrb_crime(self, sample_datasets_dir):
        ImportStatistics.delete_dataset_records("ncrb_crime")
        path = sample_datasets_dir / "ncrb_crime.csv"
        defn = DatasetManager.get_definition("ncrb_crime")
        df, _ = FileLoader.load(str(path))
        cleaned_df, _ = DataCleaner.clean(df, defn)
        records = DataNormalizer.normalize(cleaned_df, defn, "ncrb_crime")

        assert len(records) > 0
        inserted, rejected = SchemaMapper.insert_records(records, "crime_locations")
        assert inserted > 0
        assert rejected == 0

        rows = db_manager.execute_query("SELECT * FROM crime_locations WHERE dataset_key = 'ncrb_crime'")
        assert len(rows) == inserted


class TestImportStatistics:
    """Test import statistics reporting and record deletion."""

    def test_statistics_logging_and_table_counts(self):
        counts = ImportStatistics.get_table_row_counts()
        assert isinstance(counts, dict)
        assert "messages" in counts
        assert "crime_locations" in counts

        ImportStatistics.upsert_dataset_metadata(
            dataset_key="test_dataset",
            dataset_name="Test Dataset",
            source="Test Source",
            license_str="MIT",
            description="Test description",
            file_path="/tmp/test.csv",
            file_size_bytes=1024,
            total_records=10,
            imported_records=10,
            rejected_records=0,
            duplicate_records=0,
            status="COMPLETED",
        )

        stats = ImportStatistics.get_dataset_statistics("test_dataset")
        assert stats["dataset_name"] == "Test Dataset"
        assert stats["imported_records"] == 10

    def test_delete_dataset_records(self, sample_datasets_dir):
        # First ensure sms_spam has records
        path = sample_datasets_dir / "sms_spam.csv"
        defn = DatasetManager.get_definition("sms_spam")
        df, _ = FileLoader.load(str(path))
        cleaned_df, _ = DataCleaner.clean(df, defn)
        records = DataNormalizer.normalize(cleaned_df, defn, "sms_spam")
        SchemaMapper.insert_records(records, "messages")

        before_count = len(db_manager.execute_query("SELECT * FROM messages WHERE dataset_key = 'sms_spam'"))
        assert before_count > 0

        deleted = ImportStatistics.delete_dataset_records("sms_spam")
        assert deleted == before_count

        after_count = len(db_manager.execute_query("SELECT * FROM messages WHERE dataset_key = 'sms_spam'"))
        assert after_count == 0


class TestEndToEndETLWorker:
    """Synchronous end-to-end test of the ImportWorker pipeline."""

    def test_full_pipeline_ieee_fraud(self, sample_datasets_dir):
        ImportStatistics.delete_dataset_records("ieee_fraud")
        path = sample_datasets_dir / "ieee_fraud.csv"
        defn = DatasetManager.get_definition("ieee_fraud")
        worker = ImportWorker("ieee_fraud", str(path), defn, performed_by="test_runner")

        # Run synchronously
        worker.run()

        rows = db_manager.execute_query("SELECT * FROM transactions WHERE dataset_key = 'ieee_fraud'")
        assert len(rows) > 0

        meta = ImportStatistics.get_dataset_statistics("ieee_fraud")
        assert meta["status"] == "COMPLETED"
        assert meta["imported_records"] == len(rows)
