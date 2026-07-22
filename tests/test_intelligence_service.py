"""Tests for the Phase 3 complaint and investigation workflow service."""

from database.database import db_manager
from database.migrations import MigrationRunner
from services.intelligence_service import IntelligenceService


def setup_module():
    MigrationRunner.run_migrations()


def test_complaint_to_investigation_lifecycle():
    success, reference, complaint_id = IntelligenceService.create_complaint(
        "Test reporter", "Online fraud", "Test-only workflow record", priority="HIGH"
    )
    assert success and reference.startswith("CMP-") and complaint_id

    success, case_reference, case_id = IntelligenceService.create_investigation(
        "Test case", "Test-only workflow summary", complaint_id=complaint_id
    )
    assert success and case_reference.startswith("CASE-") and case_id
    assert IntelligenceService.update_investigation_status(case_id, "IN_PROGRESS")[0]

    row = db_manager.execute_single("SELECT status, complaint_id FROM investigations WHERE id = ?", (case_id,))
    assert row["status"] == "IN_PROGRESS"
    assert row["complaint_id"] == complaint_id

    with db_manager.transaction() as cursor:
        cursor.execute("DELETE FROM complaints WHERE id = ?", (complaint_id,))


def test_network_summary_is_empty_safe():
    summary = IntelligenceService.network_summary()
    assert {"nodes", "edges", "components", "hubs"} <= set(summary)
