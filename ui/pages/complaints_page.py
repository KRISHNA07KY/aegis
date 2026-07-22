"""AEGIS Sentinel - Complaints Registry Page View."""

from typing import Dict, Any
from PySide6.QtWidgets import QInputDialog, QMessageBox
from services.intelligence_service import IntelligenceService
from ui.pages.live_data_page import LiveDataPage


class ComplaintsPage(LiveDataPage):
    """Complaints Registry & Public Disclosure Intake view."""

    source = "complaints"
    panel_title = "Registered public safety complaints"
    action_label = "Register complaint"

    def run_primary_action(self) -> None:
        reporter, ok = QInputDialog.getText(self, "Register complaint", "Reporter name:")
        if not ok:
            return
        category, ok = QInputDialog.getText(self, "Register complaint", "Category:")
        if not ok:
            return
        description, ok = QInputDialog.getMultiLineText(self, "Register complaint", "Description:")
        if not ok:
            return
        success, message, _ = IntelligenceService.create_complaint(reporter, category, description)
        if success:
            QMessageBox.information(self, "Complaint registered", f"Reference: {message}")
            self.refresh_data()
        else:
            QMessageBox.warning(self, "Cannot register complaint", message)
