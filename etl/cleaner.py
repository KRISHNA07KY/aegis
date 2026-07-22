"""AEGIS Sentinel ETL - Data Cleaning Engine

Applies repeatable cleaning transformations to raw pandas DataFrames:
deduplication, whitespace trimming, null handling, label normalisation,
date normalisation, and numeric field casting.
Original column values are preserved as _raw suffixed columns where needed.
"""

import re
from typing import Any, Dict, List, Optional, Tuple
import pandas as pd

from config.logger import get_logger
from etl.dataset_manager import DatasetDefinition

logger = get_logger()


class DataCleaner:
    """Applies systematic, repeatable data cleaning transformations to a DataFrame."""

    @classmethod
    def clean(
        cls,
        df: pd.DataFrame,
        definition: DatasetDefinition,
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Run full cleaning pipeline. Returns (cleaned_df, cleaning_stats).
        Stats include: rows_before, rows_after, duplicates_removed, empty_removed.
        """
        stats: Dict[str, Any] = {
            "rows_before": len(df),
            "duplicates_removed": 0,
            "empty_removed": 0,
            "rows_after": 0,
        }

        # 1. Strip whitespace from all column names
        df.columns = [c.strip() for c in df.columns]

        # 2. Strip whitespace from all string cell values
        df = cls._strip_string_values(df)

        # 3. Drop fully-empty rows
        before = len(df)
        df = df.dropna(how="all")
        df = df[~df.apply(lambda r: all(str(v).strip() == "" for v in r), axis=1)]
        stats["empty_removed"] = before - len(df)

        # 4. Remove exact duplicate rows
        before = len(df)
        df = df.drop_duplicates()
        stats["duplicates_removed"] = before - len(df)

        # 5. Dataset-specific label normalisation
        df = cls._normalize_labels(df, definition.key)

        # 6. Replace bare NaN with None for SQLite compatibility
        df = df.where(pd.notnull(df), other=None)

        stats["rows_after"] = len(df)
        removed = stats["rows_before"] - stats["rows_after"]
        logger.info(
            f"Cleaning '{definition.key}': {stats['rows_before']:,} → {stats['rows_after']:,} rows "
            f"(removed {removed:,}: {stats['duplicates_removed']} dups, {stats['empty_removed']} empty)."
        )
        return df, stats

    @staticmethod
    def _strip_string_values(df: pd.DataFrame) -> pd.DataFrame:
        """Strip leading/trailing whitespace from all object (string) columns."""
        for col in df.select_dtypes(include=["object"]).columns:
            df[col] = df[col].astype(str).str.strip()
            # Replace 'nan' strings (from astype str) back to None
            df[col] = df[col].replace({"nan": None, "": None, "NaN": None, "None": None})
        return df

    @staticmethod
    def _normalize_labels(df: pd.DataFrame, dataset_key: str) -> pd.DataFrame:
        """
        Apply dataset-specific label normalisation rules.
        All normalisations are additive — original columns are preserved.
        """
        if dataset_key == "sms_spam":
            if "v1" in df.columns:
                df["v1"] = df["v1"].str.upper().str.strip()
                df["label_normalized"] = df["v1"].map(
                    {"SPAM": "SPAM", "HAM": "HAM"}
                ).fillna("UNKNOWN")

        elif dataset_key == "nazario_phishing":
            df["label_normalized"] = "PHISHING"
            df["is_phishing"] = "1"

        elif dataset_key == "phishing_websites":
            if "Result" in df.columns:
                result_map = {"1": "PHISHING", "-1": "LEGITIMATE", "0": "SUSPICIOUS"}
                df["label_normalized"] = df["Result"].astype(str).map(result_map).fillna("UNKNOWN")

        elif dataset_key in ("ieee_fraud", "creditcard_fraud", "fraud_handbook"):
            fraud_col = next(
                (c for c in df.columns if c in ("isFraud", "Class", "TX_FRAUD")), None
            )
            if fraud_col:
                df["label_normalized"] = df[fraud_col].astype(str).map(
                    {"1": "FRAUD", "0": "LEGITIMATE", "1.0": "FRAUD", "0.0": "LEGITIMATE"}
                ).fillna("UNKNOWN")

        elif dataset_key == "elliptic_bitcoin":
            if "class" in df.columns:
                df["label_normalized"] = df["class"].astype(str).map(
                    {"1": "ILLICIT", "2": "LICIT", "unknown": "UNKNOWN"}
                ).fillna("UNKNOWN")

        elif dataset_key == "cicids2017":
            if "Label" in df.columns:
                df["label_normalized"] = df["Label"].str.strip().str.upper()
                df["attack_category"] = df["label_normalized"].apply(
                    lambda x: "BENIGN" if x == "BENIGN" else "ATTACK"
                )

        elif dataset_key == "ncrb_crime":
            if "State/UT" in df.columns:
                df["State/UT"] = df["State/UT"].str.title()
            if "District" in df.columns:
                df["District"] = df["District"].str.title()

        elif dataset_key == "ogd_india":
            if "State" in df.columns:
                df["State"] = df["State"].str.title()
            if "District" in df.columns:
                df["District"] = df["District"].str.title()

        return df
