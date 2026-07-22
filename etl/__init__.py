"""AEGIS Sentinel ETL Engine Package.

Provides dataset loading, validation, cleaning, normalization, schema mapping,
import services, and statistics for Phase 2 Dataset Integration.
"""

from etl.dataset_manager import DatasetManager, DatasetDefinition
from etl.csv_loader import FileLoader
from etl.cleaner import DataCleaner
from etl.validator import DataValidator
from etl.normalizer import DataNormalizer
from etl.schema_mapper import SchemaMapper
from etl.import_service import ImportService
from etl.statistics import ImportStatistics

__all__ = [
    "DatasetManager",
    "DatasetDefinition",
    "FileLoader",
    "DataCleaner",
    "DataValidator",
    "DataNormalizer",
    "SchemaMapper",
    "ImportService",
    "ImportStatistics",
]
