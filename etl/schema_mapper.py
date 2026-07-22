"""AEGIS Sentinel ETL - Schema Mapper

Provides the INSERT SQL templates and column lists for each target table.
Ensures parameterized batch inserts into SQLite for all normalized records.
"""

from typing import Any, Dict, List, Optional, Tuple
import pandas as pd

from config.logger import get_logger
from database.database import db_manager

logger = get_logger()

# ── Table INSERT templates (all use ? placeholders) ──────────────────────────

_INSERT_MESSAGES = """
INSERT INTO messages
  (dataset_key, original_id, label, label_normalized, content, content_length,
   source_type, language, channel)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

_MESSAGES_COLS = [
    "dataset_key", "original_id", "label", "label_normalized", "content",
    "content_length", "source_type", "language", "channel",
]

_INSERT_EMAILS = """
INSERT INTO emails
  (dataset_key, original_id, label, label_normalized, subject, sender, recipient,
   body, is_phishing, has_attachments)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

_EMAILS_COLS = [
    "dataset_key", "original_id", "label", "label_normalized", "subject",
    "sender", "recipient", "body", "is_phishing", "has_attachments",
]

_INSERT_URLS = """
INSERT INTO urls
  (dataset_key, original_id, url, label, label_normalized, is_phishing,
   url_length, has_ip, has_https, has_at_symbol, nb_subdomains)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

_URLS_COLS = [
    "dataset_key", "original_id", "url", "label", "label_normalized",
    "is_phishing", "url_length", "has_ip", "has_https", "has_at_symbol", "nb_subdomains",
]

_INSERT_TRANSACTIONS = """
INSERT INTO transactions
  (dataset_key, original_id, transaction_ref, amount, currency, transaction_type,
   is_fraud, label_normalized, sender_account, receiver_account, timestamp_raw)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

_TRANSACTIONS_COLS = [
    "dataset_key", "original_id", "transaction_ref", "amount", "currency",
    "transaction_type", "is_fraud", "label_normalized", "sender_account",
    "receiver_account", "timestamp_raw",
]

_INSERT_GRAPH_ENTITIES = """
INSERT INTO graph_entities
  (dataset_key, original_id, entity_ref, entity_type, label, label_normalized,
   time_step, feature_count)
VALUES (?, ?, ?, ?, ?, ?, ?, ?)
"""

_GRAPH_ENTITIES_COLS = [
    "dataset_key", "original_id", "entity_ref", "entity_type", "label",
    "label_normalized", "time_step", "feature_count",
]

_INSERT_GRAPH_RELATIONSHIPS = """
INSERT INTO graph_relationships
  (dataset_key, source_entity_ref, target_entity_ref, relationship_type, weight)
VALUES (?, ?, ?, ?, ?)
"""

_INSERT_NETWORK_TRAFFIC = """
INSERT INTO network_traffic
  (dataset_key, original_id, flow_id, source_ip, dest_ip, source_port, dest_port,
   protocol, label, label_normalized, flow_duration, total_fwd_packets,
   total_bwd_packets, flow_bytes_per_sec, attack_category, timestamp_raw)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

_NETWORK_TRAFFIC_COLS = [
    "dataset_key", "original_id", "flow_id", "source_ip", "dest_ip",
    "source_port", "dest_port", "protocol", "label", "label_normalized",
    "flow_duration", "total_fwd_packets", "total_bwd_packets",
    "flow_bytes_per_sec", "attack_category", "timestamp_raw",
]

_INSERT_CRIME_LOCATIONS = """
INSERT INTO crime_locations
  (dataset_key, original_id, country, state, district, city, crime_type,
   crime_category, year, total_cases, total_arrests, total_convictions,
   latitude, longitude)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

_CRIME_LOCATIONS_COLS = [
    "dataset_key", "original_id", "country", "state", "district", "city",
    "crime_type", "crime_category", "year", "total_cases", "total_arrests",
    "total_convictions", "latitude", "longitude",
]

_INSERT_CURRENCY_IMAGES = """
INSERT INTO currency_images
  (dataset_key, original_id, file_path, file_name, denomination, currency,
   label, label_normalized, is_genuine, image_width, image_height, file_size_bytes)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

_CURRENCY_IMAGES_COLS = [
    "dataset_key", "original_id", "file_path", "file_name", "denomination",
    "currency", "label", "label_normalized", "is_genuine", "image_width",
    "image_height", "file_size_bytes",
]

# ── Mapping: target_table → (INSERT sql, columns list) ───────────────────────
TABLE_INSERT_MAP: Dict[str, Tuple[str, List[str]]] = {
    "messages": (_INSERT_MESSAGES, _MESSAGES_COLS),
    "emails": (_INSERT_EMAILS, _EMAILS_COLS),
    "urls": (_INSERT_URLS, _URLS_COLS),
    "transactions": (_INSERT_TRANSACTIONS, _TRANSACTIONS_COLS),
    "graph_entities": (_INSERT_GRAPH_ENTITIES, _GRAPH_ENTITIES_COLS),
    "network_traffic": (_INSERT_NETWORK_TRAFFIC, _NETWORK_TRAFFIC_COLS),
    "crime_locations": (_INSERT_CRIME_LOCATIONS, _CRIME_LOCATIONS_COLS),
    "currency_images": (_INSERT_CURRENCY_IMAGES, _CURRENCY_IMAGES_COLS),
}


class SchemaMapper:
    """Executes parameterized batch INSERT operations into the AEGIS SQLite schema."""

    BATCH_SIZE: int = 2000  # rows per transaction commit

    @classmethod
    def insert_records(
        cls,
        records: List[Dict[str, Any]],
        target_table: str,
    ) -> Tuple[int, int]:
        """
        Insert normalized records into target table in batches.
        Returns (inserted_count, rejected_count).
        """
        if not records:
            return 0, 0

        sql_info = TABLE_INSERT_MAP.get(target_table)
        if not sql_info:
            logger.error(f"No INSERT template for table '{target_table}'.")
            return 0, len(records)

        insert_sql, cols = sql_info
        inserted = 0
        rejected = 0

        # Process in BATCH_SIZE chunks
        for batch_start in range(0, len(records), cls.BATCH_SIZE):
            batch = records[batch_start: batch_start + cls.BATCH_SIZE]
            try:
                with db_manager.transaction() as cursor:
                    for rec in batch:
                        values = tuple(rec.get(c) for c in cols)
                        cursor.execute(insert_sql, values)
                inserted += len(batch)
            except Exception as err:
                logger.error(f"Batch insert error for '{target_table}': {err}")
                rejected += len(batch)

        logger.info(
            f"SchemaMapper: '{target_table}' inserted={inserted:,}, rejected={rejected:,}."
        )
        return inserted, rejected

    @classmethod
    def insert_graph_relationships(
        cls,
        df: pd.DataFrame,
        dataset_key: str,
    ) -> Tuple[int, int]:
        """Insert Elliptic Bitcoin edge CSV rows into graph_relationships."""
        import pandas as _pd
        inserted = 0
        rejected = 0
        batch = []

        src_col = next((c for c in df.columns if "source" in c.lower() or c == "txId1"), None)
        tgt_col = next((c for c in df.columns if "target" in c.lower() or c == "txId2"), None)
        if not src_col or not tgt_col:
            return 0, len(df)

        for _, row in df.iterrows():
            batch.append((
                dataset_key,
                str(row.get(src_col, "")),
                str(row.get(tgt_col, "")),
                "BITCOIN_EDGE",
                1.0,
            ))
            if len(batch) >= cls.BATCH_SIZE:
                try:
                    with db_manager.transaction() as cursor:
                        cursor.executemany(_INSERT_GRAPH_RELATIONSHIPS, batch)
                    inserted += len(batch)
                except Exception as e:
                    logger.error(f"Edge batch error: {e}")
                    rejected += len(batch)
                batch = []

        if batch:
            try:
                with db_manager.transaction() as cursor:
                    cursor.executemany(_INSERT_GRAPH_RELATIONSHIPS, batch)
                inserted += len(batch)
            except Exception as e:
                rejected += len(batch)

        return inserted, rejected
