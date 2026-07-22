"""AEGIS Sentinel ETL - Data Normalizer

Maps dataset-specific columns (after cleaning) into the unified AEGIS Sentinel
SQLite schema columns. Each dataset has its own normalization function.
Returns a list of dicts ready for parameterized SQLite insertion.
"""

from typing import Any, Dict, List, Optional
import pandas as pd

from config.logger import get_logger
from etl.dataset_manager import DatasetDefinition

logger = get_logger()


def _safe_int(val: Any) -> Optional[int]:
    try:
        if val is None:
            return None
        return int(float(str(val).strip()))
    except (ValueError, TypeError):
        return None


def _safe_float(val: Any) -> Optional[float]:
    try:
        if val is None:
            return None
        return float(str(val).strip())
    except (ValueError, TypeError):
        return None


def _safe_str(val: Any, max_len: int = 4096) -> Optional[str]:
    if val is None:
        return None
    s = str(val).strip()
    if s in ("nan", "None", ""):
        return None
    return s[:max_len]


class DataNormalizer:
    """Maps cleaned DataFrames to AEGIS unified schema rows."""

    @classmethod
    def normalize(
        cls,
        df: pd.DataFrame,
        definition: DatasetDefinition,
        dataset_key: str,
    ) -> List[Dict[str, Any]]:
        """
        Dispatch to the correct normalizer based on target table.
        Returns list of dicts ready for batch SQLite insertion.
        """
        dispatch = {
            "messages": cls._normalize_messages,
            "emails": cls._normalize_emails,
            "urls": cls._normalize_urls,
            "transactions": cls._normalize_transactions,
            "graph_entities": cls._normalize_graph_entities,
            "network_traffic": cls._normalize_network_traffic,
            "crime_locations": cls._normalize_crime_locations,
            "currency_images": cls._normalize_currency_images,
        }
        func = dispatch.get(definition.target_table)
        if func is None:
            logger.error(f"No normalizer for target_table='{definition.target_table}'")
            return []
        records = func(df, dataset_key)
        logger.info(f"Normalized {len(records):,} records for '{dataset_key}' → '{definition.target_table}'.")
        return records

    # ── SMS Spam ──────────────────────────────────────────────────────────────
    @staticmethod
    def _normalize_messages(df: pd.DataFrame, dataset_key: str) -> List[Dict[str, Any]]:
        records = []
        for _, row in df.iterrows():
            content = _safe_str(row.get("v2") or row.get("content") or row.get("text") or row.get("message"), 2048)
            if not content:
                continue
            label_raw = _safe_str(row.get("v1") or row.get("label") or row.get("Category"))
            label_norm = _safe_str(row.get("label_normalized")) or label_raw
            records.append({
                "dataset_key": dataset_key,
                "original_id": _safe_str(row.get("id")),
                "label": label_raw,
                "label_normalized": label_norm,
                "content": content,
                "content_length": len(content),
                "source_type": "SMS",
                "language": "en",
                "channel": "SMS",
            })
        return records

    # ── Phishing Emails ───────────────────────────────────────────────────────
    @staticmethod
    def _normalize_emails(df: pd.DataFrame, dataset_key: str) -> List[Dict[str, Any]]:
        records = []
        for _, row in df.iterrows():
            body = _safe_str(row.get("body") or row.get("text") or row.get("content"), 4096)
            if not body:
                continue
            records.append({
                "dataset_key": dataset_key,
                "original_id": _safe_str(row.get("id")),
                "label": _safe_str(row.get("label")),
                "label_normalized": _safe_str(row.get("label_normalized")) or "PHISHING",
                "subject": _safe_str(row.get("subject"), 512),
                "sender": _safe_str(row.get("sender") or row.get("from"), 256),
                "recipient": _safe_str(row.get("recipient") or row.get("to"), 256),
                "body": body,
                "is_phishing": 1,
                "has_attachments": 0,
            })
        return records

    # ── Phishing URLs ─────────────────────────────────────────────────────────
    @staticmethod
    def _normalize_urls(df: pd.DataFrame, dataset_key: str) -> List[Dict[str, Any]]:
        records = []
        for idx, row in df.iterrows():
            url = _safe_str(row.get("url") or row.get("URL"))
            label_norm = _safe_str(row.get("label_normalized") or row.get("Result"))
            if not label_norm and not url:
                continue
            # For UCI phishing dataset — URL is not present, generate synthetic reference
            if not url:
                url = f"feature_vector_{idx}"
            is_phishing = 1 if label_norm == "PHISHING" else 0
            url_len = _safe_int(row.get("url_length") or row.get("URL_Length") or len(url or ""))
            records.append({
                "dataset_key": dataset_key,
                "original_id": _safe_str(row.get("id")),
                "url": url,
                "label": _safe_str(row.get("Result") or row.get("label")),
                "label_normalized": label_norm,
                "is_phishing": is_phishing,
                "url_length": url_len,
                "has_ip": _safe_int(row.get("has_ip") or row.get("having_IP_Address")),
                "has_https": _safe_int(row.get("has_https") or row.get("SSLfinal_State")),
                "has_at_symbol": _safe_int(row.get("has_at_symbol") or row.get("having_At_Symbol")),
                "nb_subdomains": _safe_int(row.get("nb_subdomains") or row.get("having_Sub_Domain")),
            })
        return records

    # ── Financial Transactions ────────────────────────────────────────────────
    @staticmethod
    def _normalize_transactions(df: pd.DataFrame, dataset_key: str) -> List[Dict[str, Any]]:
        records = []

        # Detect column names across datasets
        id_col = next((c for c in df.columns if c in ("TransactionID", "TRANSACTION_ID")), None)
        fraud_col = next((c for c in df.columns if c in ("isFraud", "Class", "TX_FRAUD")), None)
        amt_col = next((c for c in df.columns if c in ("TransactionAmt", "Amount", "TX_AMOUNT", "amount")), None)
        time_col = next((c for c in df.columns if c in ("TransactionDT", "Time", "TX_DATETIME", "timestamp_raw")), None)
        type_col = next((c for c in df.columns if c in ("ProductCD", "TX_FRAUD_SCENARIO", "transaction_type")), None)
        sender_col = next((c for c in df.columns if c in ("CUSTOMER_ID", "sender_account")), None)
        receiver_col = next((c for c in df.columns if c in ("TERMINAL_ID", "receiver_account")), None)

        for idx, row in df.iterrows():
            amount = _safe_float(row.get(amt_col) if amt_col else None)
            if amount is not None and amount < 0:
                continue
            is_fraud_raw = _safe_int(row.get(fraud_col) if fraud_col else None)
            records.append({
                "dataset_key": dataset_key,
                "original_id": _safe_str(row.get(id_col)) if id_col else f"{dataset_key}_{idx}",
                "transaction_ref": _safe_str(row.get(id_col)) if id_col else f"{dataset_key}_{idx}",
                "amount": amount,
                "currency": "USD",
                "transaction_type": _safe_str(row.get(type_col)) if type_col else None,
                "is_fraud": is_fraud_raw if is_fraud_raw in (0, 1) else 0,
                "label_normalized": _safe_str(row.get("label_normalized")),
                "sender_account": _safe_str(row.get(sender_col)) if sender_col else None,
                "receiver_account": _safe_str(row.get(receiver_col)) if receiver_col else None,
                "timestamp_raw": _safe_str(row.get(time_col)) if time_col else None,
            })
        return records

    # ── Graph Entities (Elliptic) ─────────────────────────────────────────────
    @staticmethod
    def _normalize_graph_entities(df: pd.DataFrame, dataset_key: str) -> List[Dict[str, Any]]:
        records = []
        for _, row in df.iterrows():
            entity_ref = _safe_str(row.get("txId") or row.get("entity_ref") or row.get("id"))
            if not entity_ref:
                continue
            records.append({
                "dataset_key": dataset_key,
                "original_id": entity_ref,
                "entity_ref": entity_ref,
                "entity_type": "BITCOIN_TX",
                "label": _safe_str(row.get("class") or row.get("label")),
                "label_normalized": _safe_str(row.get("label_normalized")),
                "time_step": _safe_int(row.get("time_step")),
                "feature_count": sum(1 for v in row if v is not None),
            })
        return records

    # ── Network Traffic ───────────────────────────────────────────────────────
    @staticmethod
    def _normalize_network_traffic(df: pd.DataFrame, dataset_key: str) -> List[Dict[str, Any]]:
        records = []
        for idx, row in df.iterrows():
            records.append({
                "dataset_key": dataset_key,
                "original_id": _safe_str(row.get("Flow ID") or row.get("flow_id")) or str(idx),
                "flow_id": _safe_str(row.get("Flow ID") or row.get("flow_id")),
                "source_ip": _safe_str(row.get("Source IP") or row.get("source_ip")),
                "dest_ip": _safe_str(row.get("Destination IP") or row.get("dest_ip")),
                "source_port": _safe_int(row.get("Source Port") or row.get("source_port")),
                "dest_port": _safe_int(row.get("Destination Port") or row.get("dest_port")),
                "protocol": _safe_str(row.get("Protocol") or row.get("protocol")),
                "label": _safe_str(row.get("Label") or row.get("label")),
                "label_normalized": _safe_str(row.get("label_normalized")),
                "flow_duration": _safe_float(row.get("Flow Duration") or row.get("flow_duration")),
                "total_fwd_packets": _safe_int(row.get("Total Fwd Packets") or row.get("total_fwd_packets")),
                "total_bwd_packets": _safe_int(row.get("Total Backward Packets") or row.get("total_bwd_packets")),
                "flow_bytes_per_sec": _safe_float(row.get("Flow Bytes/s") or row.get("flow_bytes_per_sec")),
                "attack_category": _safe_str(row.get("attack_category")),
                "timestamp_raw": _safe_str(row.get("Timestamp") or row.get("timestamp_raw")),
            })
        return records

    # ── Crime Locations (NCRB / OGD) ─────────────────────────────────────────
    @staticmethod
    def _normalize_crime_locations(df: pd.DataFrame, dataset_key: str) -> List[Dict[str, Any]]:
        records = []
        for idx, row in df.iterrows():
            state = _safe_str(row.get("State/UT") or row.get("State") or row.get("state"))
            if not state:
                continue
            records.append({
                "dataset_key": dataset_key,
                "original_id": str(idx),
                "country": "India",
                "state": state,
                "district": _safe_str(row.get("District") or row.get("district")),
                "city": _safe_str(row.get("City") or row.get("city")),
                "crime_type": _safe_str(row.get("Crime Head") or row.get("crime_type")),
                "crime_category": _safe_str(row.get("crime_category")),
                "year": _safe_int(row.get("Year") or row.get("year")),
                "total_cases": _safe_int(row.get("Cases Registered") or row.get("total_cases")) or 0,
                "total_arrests": _safe_int(row.get("Persons Arrested") or row.get("total_arrests")) or 0,
                "total_convictions": _safe_int(row.get("Persons Convicted") or row.get("total_convictions")) or 0,
                "latitude": _safe_float(row.get("Latitude") or row.get("latitude")),
                "longitude": _safe_float(row.get("Longitude") or row.get("longitude")),
            })
        return records

    # ── Currency Images ───────────────────────────────────────────────────────
    @staticmethod
    def _normalize_currency_images(df: pd.DataFrame, dataset_key: str) -> List[Dict[str, Any]]:
        records = []
        for idx, row in df.iterrows():
            fp = _safe_str(row.get("file_path") or row.get("filepath"))
            fn = _safe_str(row.get("file_name") or row.get("filename"))
            if not fp and not fn:
                continue
            records.append({
                "dataset_key": dataset_key,
                "original_id": str(idx),
                "file_path": fp or fn or "",
                "file_name": fn or (fp.split("\\")[-1] if fp else ""),
                "denomination": _safe_str(row.get("denomination")),
                "currency": "INR",
                "label": _safe_str(row.get("label")),
                "label_normalized": _safe_str(row.get("label_normalized")),
                "is_genuine": _safe_int(row.get("is_genuine")) or 1,
                "image_width": _safe_int(row.get("image_width")) or 0,
                "image_height": _safe_int(row.get("image_height")) or 0,
                "file_size_bytes": _safe_int(row.get("file_size_bytes")) or 0,
            })
        return records
