"""AEGIS Sentinel - Investigations Page View."""

from typing import Dict, Any
from PySide6.QtWidgets import QInputDialog, QMessageBox
from services.intelligence_service import IntelligenceService
from ui.pages.live_data_page import LiveDataPage


class InvestigationsPage(LiveDataPage):
    """Investigations & Case Lifecycle Management view."""

    source = "investigations"
    panel_title = "Active and completed investigation cases"
    action_label = "Open investigation"

    def run_primary_action(self) -> None:
        title, ok = QInputDialog.getText(self, "Open investigation", "Case title:")
        if not ok:
            return
        summary, ok = QInputDialog.getMultiLineText(self, "Open investigation", "Case summary:")
        if not ok:
            return
        success, message, _ = IntelligenceService.create_investigation(title, summary)
        if success:
            QMessageBox.information(self, "Investigation opened", f"Case reference: {message}")
            self.refresh_data()
        else:
            QMessageBox.warning(self, "Cannot open investigation", message)
