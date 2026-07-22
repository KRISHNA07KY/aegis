"""AEGIS Sentinel ETL - Dataset Registry Manager

Defines metadata schemas for all 11 supported public datasets, provides detection,
column validation, metadata calculation, and import summary generation.
Each dataset definition is fully self-describing and reusable across ETL phases.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import os

from config.logger import get_logger

logger = get_logger()


@dataclass
class DatasetDefinition:
    """Complete metadata schema for a supported public dataset."""

    key: str                           # Unique registry key
    name: str                          # Full human-readable dataset name
    source: str                        # Source organisation / URL
    license: str                       # Dataset license
    description: str                   # What the dataset contains
    target_table: str                  # Primary SQLite target table
    supported_extensions: List[str]    # Accepted file extensions
    required_columns: List[str]        # Mandatory columns for validation
    optional_columns: List[str]        # Optional columns that may be present
    column_mapping: Dict[str, str]     # raw_col -> normalized_col mapping
    cleaning_steps: List[str]          # Description of applied cleaning
    normalization_strategy: str        # How data maps to unified schema
    phase_usage: str                   # Which future phase consumes this data


# ──────────────────────────────────────────────────────────────────────────────
#  DATASET REGISTRY — 11 Supported Public Datasets
# ──────────────────────────────────────────────────────────────────────────────

DATASET_REGISTRY: Dict[str, DatasetDefinition] = {

    "sms_spam": DatasetDefinition(
        key="sms_spam",
        name="SMS Spam Collection Dataset (UCI)",
        source="https://archive.ics.uci.edu/ml/datasets/SMS+Spam+Collection",
        license="CC BY 4.0",
        description="5,574 SMS messages labeled as spam or ham for text classification.",
        target_table="messages",
        supported_extensions=[".csv", ".txt", ".tsv"],
        required_columns=["v1", "v2"],
        optional_columns=[],
        column_mapping={"v1": "label", "v2": "content"},
        cleaning_steps=[
            "Strip whitespace from content and label",
            "Normalize label to SPAM/HAM uppercase",
            "Remove exact duplicate messages",
            "Drop rows with empty content",
            "Compute content_length from len(content)",
        ],
        normalization_strategy="Maps v1→label_normalized (SPAM/HAM), v2→content into messages table",
        phase_usage="Phase 3 AI NLP spam classifier training data",
    ),

    "nazario_phishing": DatasetDefinition(
        key="nazario_phishing",
        name="Nazario Phishing Corpus",
        source="https://monkey.org/~jose/phishing/",
        license="Public Research Use",
        description="Phishing email corpus collected by Jose Nazario for email security research.",
        target_table="emails",
        supported_extensions=[".csv", ".txt", ".eml"],
        required_columns=["body"],
        optional_columns=["subject", "sender", "recipient", "label"],
        column_mapping={
            "body": "body", "subject": "subject",
            "sender": "sender", "recipient": "recipient", "label": "label",
        },
        cleaning_steps=[
            "Strip HTML tags from email body",
            "Normalize whitespace in subject/body",
            "Set is_phishing=1 for all records (corpus is all phishing)",
            "Drop rows with empty body",
            "Trim sender/recipient fields",
        ],
        normalization_strategy="Maps email fields into emails table with is_phishing=1 baseline",
        phase_usage="Phase 3 AI phishing email classifier training data",
    ),

    "phishing_websites": DatasetDefinition(
        key="phishing_websites",
        name="Phishing Websites Dataset (UCI)",
        source="https://archive.ics.uci.edu/ml/datasets/Phishing+Websites",
        license="CC BY 4.0",
        description="11,055 website URLs with 30 features for phishing detection classification.",
        target_table="urls",
        supported_extensions=[".csv", ".arff"],
        required_columns=["Result"],
        optional_columns=[
            "having_IP_Address", "URL_Length", "Shortining_Service",
            "having_At_Symbol", "double_slash_redirecting", "Prefix_Suffix",
            "having_Sub_Domain", "SSLfinal_State", "Domain_registeration_length",
            "Favicon", "port", "HTTPS_token"
        ],
        column_mapping={
            "Result": "label", "URL_Length": "url_length",
            "having_IP_Address": "has_ip", "having_At_Symbol": "has_at_symbol",
            "SSLfinal_State": "has_https", "having_Sub_Domain": "nb_subdomains",
        },
        cleaning_steps=[
            "Normalize Result: 1→PHISHING, -1→LEGITIMATE, 0→SUSPICIOUS",
            "Drop rows with all-null feature values",
            "Cast numeric feature columns to integer",
            "Validate Result is in {-1, 0, 1}",
        ],
        normalization_strategy="Maps UCI feature columns into urls table with normalized label",
        phase_usage="Phase 3 AI phishing URL detection model",
    ),

    "ieee_fraud": DatasetDefinition(
        key="ieee_fraud",
        name="IEEE-CIS Fraud Detection Dataset",
        source="https://www.kaggle.com/c/ieee-fraud-detection",
        license="Kaggle Competition License",
        description="590,540 transactions with identity and transaction features for fraud detection.",
        target_table="transactions",
        supported_extensions=[".csv"],
        required_columns=["TransactionID", "isFraud", "TransactionAmt"],
        optional_columns=[
            "TransactionDT", "ProductCD", "card1", "card2", "card3",
            "card4", "card5", "card6", "addr1", "addr2", "P_emaildomain", "R_emaildomain"
        ],
        column_mapping={
            "TransactionID": "original_id",
            "isFraud": "is_fraud",
            "TransactionAmt": "amount",
            "TransactionDT": "timestamp_raw",
            "ProductCD": "transaction_type",
        },
        cleaning_steps=[
            "Cast isFraud to integer (0/1)",
            "Drop rows where TransactionAmt is null or negative",
            "Normalize TransactionDT from seconds-since-reference to ISO date string",
            "Strip leading/trailing whitespace from string columns",
        ],
        normalization_strategy="Maps TransactionID+isFraud+Amount into transactions table",
        phase_usage="Phase 5 financial fraud detection model training",
    ),

    "creditcard_fraud": DatasetDefinition(
        key="creditcard_fraud",
        name="Credit Card Fraud Detection Dataset (Kaggle / ULB)",
        source="https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud",
        license="DbCL v1.0",
        description="284,807 credit card transactions with PCA-anonymized features (V1–V28) and Class label.",
        target_table="transactions",
        supported_extensions=[".csv"],
        required_columns=["Time", "Amount", "Class"],
        optional_columns=["V1", "V2", "V3", "V4", "V5", "V6", "V7", "V8",
                          "V9", "V10", "V11", "V12", "V13", "V14", "V15",
                          "V16", "V17", "V18", "V19", "V20", "V21", "V22",
                          "V23", "V24", "V25", "V26", "V27", "V28"],
        column_mapping={
            "Time": "timestamp_raw", "Amount": "amount",
            "Class": "is_fraud",
        },
        cleaning_steps=[
            "Cast Class to integer (0=legitimate, 1=fraud)",
            "Drop rows with null Amount or null Class",
            "Validate Amount >= 0",
            "Generate transaction_ref as 'CC_{row_index}'",
        ],
        normalization_strategy="Maps Class+Amount+Time into transactions table with dataset_key='creditcard_fraud'",
        phase_usage="Phase 5 credit card fraud anomaly detection",
    ),

    "elliptic_bitcoin": DatasetDefinition(
        key="elliptic_bitcoin",
        name="Elliptic Bitcoin Dataset",
        source="https://www.kaggle.com/datasets/ellipticco/elliptic-data-set",
        license="CC BY 4.0",
        description="203,769 Bitcoin transaction nodes with 166 features classified as licit/illicit.",
        target_table="graph_entities",
        supported_extensions=[".csv"],
        required_columns=["txId"],
        optional_columns=["class", "time_step"],
        column_mapping={
            "txId": "entity_ref",
            "class": "label",
            "time_step": "time_step",
        },
        cleaning_steps=[
            "Normalize class: 1→ILLICIT, 2→LICIT, unknown→UNKNOWN",
            "Drop rows with null txId",
            "Cast time_step to integer where present",
            "Count non-null features → feature_count",
        ],
        normalization_strategy="Maps txId→entity_ref, class→label into graph_entities; edges CSV→graph_relationships",
        phase_usage="Phase 4 blockchain fraud network graph analytics",
    ),

    "cicids2017": DatasetDefinition(
        key="cicids2017",
        name="CICIDS2017 Network Intrusion Detection Dataset",
        source="https://www.unb.ca/cic/datasets/ids-2017.html",
        license="Public Research",
        description="Network traffic flows captured over 5 days with 15 attack categories.",
        target_table="network_traffic",
        supported_extensions=[".csv"],
        required_columns=["Label"],
        optional_columns=[
            "Flow ID", "Source IP", "Destination IP", "Source Port",
            "Destination Port", "Protocol", "Flow Duration",
            "Total Fwd Packets", "Total Backward Packets",
            "Flow Bytes/s", "Timestamp"
        ],
        column_mapping={
            "Flow ID": "flow_id", "Source IP": "source_ip",
            "Destination IP": "dest_ip", "Source Port": "source_port",
            "Destination Port": "dest_port", "Protocol": "protocol",
            "Label": "label", "Flow Duration": "flow_duration",
            "Total Fwd Packets": "total_fwd_packets",
            "Total Backward Packets": "total_bwd_packets",
            "Flow Bytes/s": "flow_bytes_per_sec",
            "Timestamp": "timestamp_raw",
        },
        cleaning_steps=[
            "Normalize Label: BENIGN→BENIGN, all others→attack category uppercase",
            "Drop rows with infinite Flow Bytes/s values",
            "Cast Source/Destination Port to integer",
            "Strip whitespace from all column names",
            "Drop rows with all-null flow feature values",
        ],
        normalization_strategy="Maps network flow columns into network_traffic table with normalized attack labels",
        phase_usage="Phase 4 network intrusion pattern analysis",
    ),

    "indian_currency": DatasetDefinition(
        key="indian_currency",
        name="Indian Currency Note Dataset",
        source="https://www.kaggle.com/datasets/vishesh1412/indian-currency-note-images",
        license="Public Research",
        description="Images of Indian currency notes (genuine/counterfeit) across denominations.",
        target_table="currency_images",
        supported_extensions=[".jpg", ".jpeg", ".png", ".bmp"],
        required_columns=[],
        optional_columns=["denomination", "label"],
        column_mapping={"filename": "file_name", "filepath": "file_path"},
        cleaning_steps=[
            "Validate image file existence and readability",
            "Extract denomination from directory name (e.g. '100', '500', '2000')",
            "Derive label from directory name (genuine/fake/counterfeit)",
            "Compute file_size_bytes from file stat",
            "Skip corrupt/unreadable images",
        ],
        normalization_strategy="Scans image directory tree, maps file paths into currency_images table",
        phase_usage="Phase 6 counterfeit currency OpenCV forensics detection",
    ),

    "ncrb_crime": DatasetDefinition(
        key="ncrb_crime",
        name="NCRB Crime Statistics India",
        source="https://ncrb.gov.in/crime-in-india-statistics",
        license="Government Open Data License India v1.0",
        description="National Crime Records Bureau annual crime statistics by state and district.",
        target_table="crime_locations",
        supported_extensions=[".csv", ".xlsx"],
        required_columns=["State/UT"],
        optional_columns=[
            "District", "Year", "Crime Head", "Cases Registered",
            "Cases Charge Sheeted", "Persons Arrested", "Persons Convicted"
        ],
        column_mapping={
            "State/UT": "state", "District": "district",
            "Year": "year", "Crime Head": "crime_type",
            "Cases Registered": "total_cases",
            "Persons Arrested": "total_arrests",
            "Persons Convicted": "total_convictions",
        },
        cleaning_steps=[
            "Strip leading/trailing whitespace from all string columns",
            "Normalize state/UT names to title case",
            "Cast Year to integer",
            "Cast numeric case columns to integer, fill nulls with 0",
            "Drop rows with null State/UT",
        ],
        normalization_strategy="Maps NCRB annual crime stats into crime_locations table by state/district/year",
        phase_usage="Phase 7 GeoCrime spatial heatmap and risk analytics",
    ),

    "ogd_india": DatasetDefinition(
        key="ogd_india",
        name="Open Government Data India (State/District Coordinates)",
        source="https://data.gov.in/",
        license="National Data Sharing and Accessibility Policy (NDSAP)",
        description="State and district geo-coordinates from India's Open Government Data platform.",
        target_table="crime_locations",
        supported_extensions=[".csv", ".json"],
        required_columns=["State"],
        optional_columns=["District", "Latitude", "Longitude", "Population"],
        column_mapping={
            "State": "state", "District": "district",
            "Latitude": "latitude", "Longitude": "longitude",
        },
        cleaning_steps=[
            "Drop rows with null State",
            "Normalize State and District to title case",
            "Cast Latitude and Longitude to float",
            "Validate latitude in [-90, 90] and longitude in [-180, 180]",
        ],
        normalization_strategy="Merges geospatial coordinates into crime_locations for map enrichment",
        phase_usage="Phase 7 GeoCrime geo-enrichment and district boundary mapping",
    ),

    "fraud_handbook": DatasetDefinition(
        key="fraud_handbook",
        name="Fraud Detection Handbook Dataset",
        source="https://github.com/Fraud-Detection-Handbook/fraud-detection-handbook",
        license="MIT",
        description="Simulated credit card transactions for fraud detection benchmarking with full feature set.",
        target_table="transactions",
        supported_extensions=[".csv", ".pkl"],
        required_columns=["TRANSACTION_ID", "TX_FRAUD", "TX_AMOUNT"],
        optional_columns=[
            "TX_DATETIME", "CUSTOMER_ID", "TERMINAL_ID",
            "TX_FRAUD_SCENARIO", "TX_TIME_SECONDS", "TX_TIME_DAYS"
        ],
        column_mapping={
            "TRANSACTION_ID": "original_id",
            "TX_FRAUD": "is_fraud",
            "TX_AMOUNT": "amount",
            "TX_DATETIME": "timestamp_raw",
            "CUSTOMER_ID": "sender_account",
            "TERMINAL_ID": "receiver_account",
            "TX_FRAUD_SCENARIO": "transaction_type",
        },
        cleaning_steps=[
            "Cast TX_FRAUD to integer (0/1)",
            "Drop rows with null TX_AMOUNT or negative TX_AMOUNT",
            "Normalize TX_DATETIME to ISO 8601 string",
            "Fill missing TERMINAL_ID with 'UNKNOWN'",
        ],
        normalization_strategy="Maps handbook transaction fields into transactions table for unified analysis",
        phase_usage="Phase 5 fraud detection model benchmarking and financial intelligence",
    ),
}


class DatasetManager:
    """Registry accessor and dataset validation entry point."""

    @staticmethod
    def get_all_definitions() -> List[DatasetDefinition]:
        """Return list of all registered dataset definitions."""
        return list(DATASET_REGISTRY.values())

    @staticmethod
    def get_definition(key: str) -> Optional[DatasetDefinition]:
        """Retrieve dataset definition by key."""
        return DATASET_REGISTRY.get(key)

    @classmethod
    def detect_dataset_from_file(cls, file_path: str) -> Optional[DatasetDefinition]:
        """
        Attempt to auto-detect dataset based on file name and extension.
        Returns matching DatasetDefinition or None if unrecognised.
        """
        p = Path(file_path)
        ext = p.suffix.lower()
        name_lower = p.stem.lower()

        hints = {
            "creditcard": "creditcard_fraud",
            "credit_card": "creditcard_fraud",
            "fraud_handbook": "fraud_handbook",
            "handbook": "fraud_handbook",
            "sms": "sms_spam",
            "spam": "sms_spam",
            "phishing": "nazario_phishing",
            "nazario": "nazario_phishing",
            "uci": "phishing_websites",
            "ieee": "ieee_fraud",
            "transaction": "ieee_fraud",
            "elliptic": "elliptic_bitcoin",
            "bitcoin": "elliptic_bitcoin",
            "cicids": "cicids2017",
            "ids": "cicids2017",
            "currency": "indian_currency",
            "ncrb": "ncrb_crime",
            "crime": "ncrb_crime",
            "ogd": "ogd_india",
            "india": "ogd_india",
        }

        for hint, key in hints.items():
            if hint in name_lower:
                defn = DATASET_REGISTRY.get(key)
                if defn and ext in defn.supported_extensions:
                    logger.info(f"Auto-detected dataset '{key}' for file '{p.name}'")
                    return defn

        logger.warning(f"Could not auto-detect dataset for file '{p.name}'.")
        return None

    @classmethod
    def validate_file_extension(cls, file_path: str, dataset_key: str) -> Tuple[bool, str]:
        """Validate that file extension matches dataset supported extensions."""
        defn = cls.get_definition(dataset_key)
        if not defn:
            return False, f"Dataset key '{dataset_key}' not found in registry."
        ext = Path(file_path).suffix.lower()
        if ext not in defn.supported_extensions:
            return False, (
                f"Unsupported file type '{ext}' for dataset '{dataset_key}'. "
                f"Supported: {defn.supported_extensions}"
            )
        return True, "File extension valid."

    @classmethod
    def get_dataset_info(cls, key: str) -> Optional[Dict[str, Any]]:
        """Return a display-ready metadata dictionary for a dataset."""
        defn = cls.get_definition(key)
        if not defn:
            return None
        return {
            "key": defn.key,
            "name": defn.name,
            "source": defn.source,
            "license": defn.license,
            "description": defn.description,
            "target_table": defn.target_table,
            "supported_extensions": ", ".join(defn.supported_extensions),
            "required_columns": ", ".join(defn.required_columns) or "None (image dataset)",
            "phase_usage": defn.phase_usage,
            "cleaning_steps": defn.cleaning_steps,
            "normalization_strategy": defn.normalization_strategy,
        }
