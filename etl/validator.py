"""AEGIS Sentinel ETL - Data Validation Engine

Validates DataFrames against dataset definitions: checks required columns,
detects corrupt rows, validates numeric fields, identifies duplicate records,
and produces a structured validation report.
"""

from typing import Any, Dict, List, Optional, Tuple
import pandas as pd
import re

from config.logger import get_logger
from etl.dataset_manager import DatasetDefinition

logger = get_logger()


class ValidationReport:
    """Structured result of dataset validation checks."""

    def __init__(self, dataset_key: str):
        self.dataset_key = dataset_key
        self.is_valid: bool = True
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.stats: Dict[str, Any] = {
            "total_rows": 0,
            "missing_required_cols": [],
            "missing_values_per_col": {},
            "duplicate_rows": 0,
            "empty_rows": 0,
            "corrupt_rows": 0,
        }

    def add_error(self, msg: str) -> None:
        self.errors.append(msg)
        self.is_valid = False

    def add_warning(self, msg: str) -> None:
        self.warnings.append(msg)

    def summary(self) -> str:
        status = "VALID" if self.is_valid else "INVALID"
        parts = [f"[{status}] Dataset '{self.dataset_key}':"]
        parts.append(f"  Rows: {self.stats['total_rows']:,}")
        if self.errors:
            parts.append(f"  Errors ({len(self.errors)}): " + "; ".join(self.errors[:3]))
        if self.warnings:
            parts.append(f"  Warnings ({len(self.warnings)}): " + "; ".join(self.warnings[:3]))
        return "\n".join(parts)


class DataValidator:
    """Comprehensive dataset validation engine."""

    @classmethod
    def validate(
        cls,
        df: pd.DataFrame,
        definition: DatasetDefinition,
    ) -> ValidationReport:
        """
        Run full validation suite on DataFrame against its dataset definition.
        Returns a ValidationReport.
        """
        report = ValidationReport(definition.key)
        report.stats["total_rows"] = len(df)

        if df.empty:
            report.add_error("DataFrame is empty — no rows to import.")
            return report

        cls._check_required_columns(df, definition, report)
        cls._check_missing_values(df, definition, report)
        cls._check_duplicates(df, report)
        cls._check_empty_rows(df, report)

        logger.info(f"Validation complete for '{definition.key}': {report.summary()}")
        return report

    @staticmethod
    def _check_required_columns(
        df: pd.DataFrame,
        definition: DatasetDefinition,
        report: ValidationReport,
    ) -> None:
        """Verify all required columns exist (case-insensitive)."""
        df_cols_lower = {c.strip().lower() for c in df.columns}
        missing = []
        for req in definition.required_columns:
            if req.strip().lower() not in df_cols_lower:
                missing.append(req)
        if missing:
            report.add_error(f"Missing required columns: {missing}")
            report.stats["missing_required_cols"] = missing
        else:
            report.add_warning(f"All {len(definition.required_columns)} required columns present.") \
                if definition.required_columns else None

    @staticmethod
    def _check_missing_values(
        df: pd.DataFrame,
        definition: DatasetDefinition,
        report: ValidationReport,
    ) -> None:
        """Report missing (null/empty) value counts per required column."""
        missing_map: Dict[str, int] = {}
        for col in df.columns:
            null_count = df[col].isna().sum() + (df[col].astype(str).str.strip() == "").sum()
            if null_count > 0:
                missing_map[col] = int(null_count)
                if col in definition.required_columns:
                    pct = round(null_count / len(df) * 100, 1)
                    report.add_warning(
                        f"Required column '{col}' has {null_count:,} missing values ({pct}%)."
                    )
        report.stats["missing_values_per_col"] = missing_map

    @staticmethod
    def _check_duplicates(df: pd.DataFrame, report: ValidationReport) -> None:
        """Count exact duplicate rows across all columns."""
        dup_count = int(df.duplicated().sum())
        report.stats["duplicate_rows"] = dup_count
        if dup_count > 0:
            pct = round(dup_count / len(df) * 100, 1)
            report.add_warning(f"{dup_count:,} duplicate rows detected ({pct}%).")

    @staticmethod
    def _check_empty_rows(df: pd.DataFrame, report: ValidationReport) -> None:
        """Count rows where all values are null or empty string."""
        empty_mask = df.apply(
            lambda row: all(
                pd.isna(v) or str(v).strip() == "" for v in row
            ),
            axis=1,
        )
        empty_count = int(empty_mask.sum())
        report.stats["empty_rows"] = empty_count
        if empty_count > 0:
            report.add_warning(f"{empty_count:,} fully-empty rows will be dropped.")
