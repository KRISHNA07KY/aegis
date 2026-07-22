"""AEGIS Sentinel ETL - Universal File Loader

Loads CSV, TSV, Excel, JSON, and TXT files into pandas DataFrames.
Provides file metadata detection and size reporting for all supported formats.
Image directories are handled by the ImageLoader utility.
"""

from pathlib import Path
from typing import Optional, Tuple
import json

import pandas as pd

from config.logger import get_logger

logger = get_logger()


class FileLoader:
    """Multi-format file loader returning pandas DataFrames."""

    # Maximum rows loaded per single import to protect SQLite memory
    MAX_ROWS_PER_IMPORT: int = 500_000

    @classmethod
    def load(
        cls,
        file_path: str,
        encoding: str = "utf-8",
        separator: Optional[str] = None,
        max_rows: Optional[int] = None,
    ) -> Tuple[Optional[pd.DataFrame], str]:
        """
        Load a file into a DataFrame.
        Returns (DataFrame, message). DataFrame is None on failure.
        """
        p = Path(file_path)
        if not p.exists():
            return None, f"File not found: {file_path}"
        if not p.is_file():
            return None, f"Path is not a file: {file_path}"

        ext = p.suffix.lower()
        limit = min(max_rows or cls.MAX_ROWS_PER_IMPORT, cls.MAX_ROWS_PER_IMPORT)

        try:
            if ext in (".csv", ".tsv", ".txt"):
                sep = separator or ("\t" if ext == ".tsv" else ",")
                df = cls._load_csv(file_path, sep, encoding, limit)
            elif ext in (".xlsx", ".xls"):
                df = cls._load_excel(file_path, limit)
            elif ext == ".json":
                df = cls._load_json(file_path, limit)
            elif ext == ".arff":
                df = cls._load_arff(file_path, limit)
            else:
                return None, f"Unsupported file extension: '{ext}'"

            logger.info(f"Loaded {len(df):,} rows from '{p.name}'.")
            return df, f"Loaded {len(df):,} rows from '{p.name}'."

        except Exception as exc:
            logger.error(f"FileLoader error on '{p.name}': {exc}")
            return None, f"Load failed: {exc}"

    @staticmethod
    def _load_csv(file_path: str, sep: str, encoding: str, limit: int) -> pd.DataFrame:
        """Load delimited text file, trying multiple encodings on failure."""
        encodings = [encoding, "latin-1", "iso-8859-1", "cp1252"]
        last_err: Optional[Exception] = None
        for enc in encodings:
            try:
                df = pd.read_csv(
                    file_path,
                    sep=sep,
                    encoding=enc,
                    nrows=limit,
                    on_bad_lines="skip",
                    engine="python",
                    dtype=str,    # Load all as strings — cleaner normalises types later
                )
                # Strip whitespace from all column names
                df.columns = [c.strip() for c in df.columns]
                return df
            except UnicodeDecodeError as e:
                last_err = e
                continue
            except Exception as e:
                raise e
        raise last_err  # type: ignore

    @staticmethod
    def _load_excel(file_path: str, limit: int) -> pd.DataFrame:
        df = pd.read_excel(file_path, nrows=limit, dtype=str)
        df.columns = [c.strip() for c in df.columns]
        return df

    @staticmethod
    def _load_json(file_path: str, limit: int) -> pd.DataFrame:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            df = pd.DataFrame(data[:limit])
        elif isinstance(data, dict):
            df = pd.DataFrame([data])
        else:
            raise ValueError("Unsupported JSON structure — expected list or object.")
        df.columns = [c.strip() for c in df.columns]
        return df

    @staticmethod
    def _load_arff(file_path: str, limit: int) -> pd.DataFrame:
        """Parse Weka ARFF format into a DataFrame."""
        rows = []
        columns: list = []
        in_data = False
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("%"):
                    continue
                if line.lower().startswith("@attribute"):
                    parts = line.split()
                    if len(parts) >= 2:
                        columns.append(parts[1].strip("'\""))
                elif line.lower().startswith("@data"):
                    in_data = True
                elif in_data:
                    if len(rows) >= limit:
                        break
                    rows.append(line.split(","))

        df = pd.DataFrame(rows, columns=columns if columns else None)
        return df

    @staticmethod
    def get_file_info(file_path: str) -> dict:
        """Return basic file metadata without loading the full file."""
        p = Path(file_path)
        if not p.exists() or not p.is_file():
            return {"exists": False}

        stat = p.stat()
        # Peek at first line for column count estimate
        col_count = 0
        try:
            with open(p, "r", encoding="utf-8", errors="replace") as f:
                header = f.readline().strip()
                col_count = len(header.split(","))
        except Exception:
            pass

        return {
            "exists": True,
            "name": p.name,
            "extension": p.suffix.lower(),
            "size_bytes": stat.st_size,
            "size_mb": round(stat.st_size / (1024 * 1024), 2),
            "estimated_columns": col_count,
        }


class ImageDirectoryLoader:
    """Loads image file paths from a directory tree for currency_images dataset."""

    SUPPORTED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

    @classmethod
    def load_directory(
        cls, directory: str, max_images: int = 50_000
    ) -> Tuple[Optional[pd.DataFrame], str]:
        """Recursively scan image directory, return DataFrame of image file records."""
        base = Path(directory)
        if not base.exists() or not base.is_dir():
            return None, f"Directory not found: {directory}"

        records = []
        for img_path in base.rglob("*"):
            if len(records) >= max_images:
                break
            if img_path.suffix.lower() not in cls.SUPPORTED_IMAGE_EXTENSIONS:
                continue

            # Infer denomination and label from parent directory names
            parts = img_path.relative_to(base).parts
            denomination = ""
            label = "UNKNOWN"

            for part in parts:
                p_lower = part.lower()
                if any(c.isdigit() for c in part):
                    denomination = part
                if "genuine" in p_lower or "real" in p_lower or "authentic" in p_lower:
                    label = "GENUINE"
                elif "fake" in p_lower or "counterfeit" in p_lower or "forged" in p_lower:
                    label = "COUNTERFEIT"

            try:
                stat = img_path.stat()
                file_size = stat.st_size
            except Exception:
                file_size = 0

            records.append({
                "file_path": str(img_path),
                "file_name": img_path.name,
                "denomination": denomination,
                "label": label,
                "label_normalized": label,
                "file_size_bytes": file_size,
                "is_genuine": 1 if label == "GENUINE" else 0,
            })

        if not records:
            return None, f"No supported images found in: {directory}"

        df = pd.DataFrame(records)
        logger.info(f"ImageDirectoryLoader found {len(df):,} images in '{base.name}'.")
        return df, f"Found {len(df):,} image files."
