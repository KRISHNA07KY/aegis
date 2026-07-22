"""Read-only intelligence analytics and safe operational workflow commands."""

from __future__ import annotations

import datetime
import uuid
from collections import defaultdict
from typing import Any, Dict, List, Optional, Tuple

from database.database import db_manager


class IntelligenceService:
    """Keeps SQL, validation, and analytical calculations out of UI widgets."""

    _TABLES = {
        "messages": ("messages", ["id", "label_normalized", "content", "channel", "imported_at"]),
        "transactions": ("transactions", ["id", "transaction_ref", "amount", "currency", "is_fraud", "sender_account", "receiver_account"]),
        "crime_locations": ("crime_locations", ["id", "state", "district", "crime_type", "year", "total_cases"]),
        "currency_images": ("currency_images", ["id", "file_name", "denomination", "label_normalized", "is_genuine", "imported_at"]),
        "network_traffic": ("network_traffic", ["id", "source_ip", "dest_ip", "protocol", "label_normalized", "attack_category"]),
        "complaints": ("complaints", ["id", "reference", "reporter_name", "category", "priority", "status", "created_at"]),
        "investigations": ("investigations", ["id", "case_reference", "title", "priority", "status", "assigned_to", "created_at"]),
    }

    @staticmethod
    def _reference(prefix: str) -> str:
        return f"{prefix}-{datetime.datetime.now(datetime.timezone.utc):%Y%m%d}-{uuid.uuid4().hex[:6].upper()}"

    @classmethod
    def overview_metrics(cls) -> Dict[str, int]:
        names = ("complaints", "investigations", "transactions", "messages", "graph_entities", "currency_images")
        metrics: Dict[str, int] = {}
        for name in names:
            row = db_manager.execute_single(f"SELECT COUNT(*) AS count FROM {name}")
            metrics[name] = int(row["count"]) if row else 0
        return metrics

    @classmethod
    def fetch_rows(cls, source: str, limit: int = 200) -> Tuple[List[str], List[Dict[str, Any]]]:
        if source not in cls._TABLES:
            raise ValueError(f"Unsupported intelligence source: {source}")
        table, columns = cls._TABLES[source]
        rows = db_manager.execute_query(
            f"SELECT {', '.join(columns)} FROM {table} ORDER BY id DESC LIMIT ?", (max(1, min(limit, 1000)),)
        )
        return columns, [dict(row) for row in rows]

    @classmethod
    def create_complaint(cls, reporter_name: str, category: str, description: str,
                         contact: str = "", priority: str = "MEDIUM") -> Tuple[bool, str, Optional[int]]:
        if not reporter_name.strip() or not category.strip() or not description.strip():
            return False, "Reporter, category, and description are required.", None
        if priority.upper() not in {"LOW", "MEDIUM", "HIGH", "CRITICAL"}:
            return False, "Priority must be LOW, MEDIUM, HIGH, or CRITICAL.", None
        reference = cls._reference("CMP")
        with db_manager.transaction() as cursor:
            cursor.execute(
                "INSERT INTO complaints (reference, reporter_name, contact, category, description, priority) VALUES (?, ?, ?, ?, ?, ?)",
                (reference, reporter_name.strip(), contact.strip(), category.strip(), description.strip(), priority.upper()),
            )
            complaint_id = cursor.lastrowid
            cursor.execute("INSERT INTO audit_system (event_type, component, message, severity) VALUES (?, ?, ?, ?)",
                           ("COMPLAINT_CREATED", "INTELLIGENCE", f"Complaint {reference} registered.", "INFO"))
        return True, reference, complaint_id

    @classmethod
    def create_investigation(cls, title: str, summary: str, complaint_id: Optional[int] = None,
                             priority: str = "MEDIUM", assigned_to: str = "") -> Tuple[bool, str, Optional[int]]:
        if not title.strip() or not summary.strip():
            return False, "Case title and summary are required.", None
        reference = cls._reference("CASE")
        with db_manager.transaction() as cursor:
            cursor.execute(
                "INSERT INTO investigations (case_reference, title, summary, complaint_id, priority, assigned_to) VALUES (?, ?, ?, ?, ?, ?)",
                (reference, title.strip(), summary.strip(), complaint_id, priority.upper(), assigned_to.strip() or None),
            )
            case_id = cursor.lastrowid
            cursor.execute("INSERT INTO investigation_events (investigation_id, event_type, note) VALUES (?, ?, ?)",
                           (case_id, "CASE_CREATED", "Investigation created."))
        return True, reference, case_id

    @classmethod
    def update_investigation_status(cls, case_id: int, status: str, note: str = "") -> Tuple[bool, str]:
        status = status.upper()
        if status not in {"OPEN", "IN_PROGRESS", "ON_HOLD", "CLOSED"}:
            return False, "Invalid investigation status."
        with db_manager.transaction() as cursor:
            cursor.execute("UPDATE investigations SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?", (status, case_id))
            if cursor.rowcount != 1:
                return False, "Investigation not found."
            cursor.execute("INSERT INTO investigation_events (investigation_id, event_type, note) VALUES (?, ?, ?)",
                           (case_id, "STATUS_CHANGED", note.strip() or f"Status set to {status}."))
        return True, "Investigation updated."

    @classmethod
    def network_summary(cls) -> Dict[str, Any]:
        """Build a compact graph summary from imported relation and transaction data."""
        adjacency: Dict[str, set] = defaultdict(set)
        for row in db_manager.execute_query("SELECT source_entity_ref, target_entity_ref FROM graph_relationships LIMIT 10000"):
            source, target = row["source_entity_ref"], row["target_entity_ref"]
            if source and target:
                adjacency[source].add(target); adjacency[target].add(source)
        for row in db_manager.execute_query("SELECT sender_account, receiver_account FROM transactions WHERE sender_account IS NOT NULL AND receiver_account IS NOT NULL LIMIT 10000"):
            source, target = row["sender_account"], row["receiver_account"]
            if source and target:
                adjacency[source].add(target); adjacency[target].add(source)
        visited, components = set(), 0
        for node in adjacency:
            if node in visited:
                continue
            components += 1; stack = [node]; visited.add(node)
            while stack:
                current = stack.pop()
                for neighbour in adjacency[current]:
                    if neighbour not in visited:
                        visited.add(neighbour); stack.append(neighbour)
        hubs = sorted(((node, len(neighbours)) for node, neighbours in adjacency.items()), key=lambda item: (-item[1], item[0]))[:10]
        return {"nodes": len(adjacency), "edges": sum(len(v) for v in adjacency.values()) // 2,
                "components": components, "hubs": hubs}

    @classmethod
    def geo_hotspots(cls, limit: int = 20) -> List[Dict[str, Any]]:
        rows = db_manager.execute_query(
            "SELECT COALESCE(state, 'Unknown') AS state, COALESCE(district, 'Unknown') AS district, "
            "SUM(COALESCE(total_cases, 0)) AS total_cases, COUNT(*) AS records "
            "FROM crime_locations GROUP BY state, district ORDER BY total_cases DESC, records DESC LIMIT ?", (limit,))
        return [dict(row) for row in rows]
