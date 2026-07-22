"""AEGIS Sentinel - System Audit & Logs Page View."""

from typing import Dict, Any
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from config.theme import ThemeColors
from database.database import db_manager
from ui.pages.base_page import BasePage


class AuditLogsPage(BasePage):
    """System Audit Trail & Live Event Log view."""

    def __init__(self, nav_data: Dict[str, Any], parent=None):
        super().__init__(nav_data, parent)
        self._add_audit_table()

    def _add_audit_table(self) -> None:
        """Add live audit table showing events stored in SQLite audit_system table."""
        table_frame = QFrame()
        table_frame.setStyleSheet(
            f"QFrame {{ background: {ThemeColors.BG_SURFACE}; border: 1px solid {ThemeColors.BORDER_DEFAULT}; border-radius: 10px; padding: 16px; }}"
        )
        layout = QVBoxLayout(table_frame)

        header = QLabel("Live System Audit Events (`audit_system`)")
        header.setStyleSheet(f"font-size: 14px; font-weight: 700; color: {ThemeColors.TEXT_CYAN}; border: none;")
        layout.addWidget(header)

        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["ID", "Event Type", "Component", "Message", "Timestamp"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.setStyleSheet(
            f"""
            QTableWidget {{
                background-color: {ThemeColors.BG_DARK};
                gridline-color: {ThemeColors.BORDER_DEFAULT};
                color: {ThemeColors.TEXT_PRIMARY};
                border: 1px solid {ThemeColors.BORDER_DEFAULT};
                border-radius: 6px;
            }}
            QHeaderView::section {{
                background-color: {ThemeColors.BG_SURFACE_HOVER};
                color: {ThemeColors.TEXT_CYAN};
                font-weight: bold;
                padding: 6px;
                border: none;
            }}
            """
        )

        try:
            rows = db_manager.execute_query("SELECT id, event_type, component, message, timestamp FROM audit_system ORDER BY id DESC LIMIT 20")
            table.setRowCount(len(rows))
            for idx, r in enumerate(rows):
                table.setItem(idx, 0, QTableWidgetItem(str(r["id"])))
                table.setItem(idx, 1, QTableWidgetItem(r["event_type"]))
                table.setItem(idx, 2, QTableWidgetItem(r["component"]))
                table.setItem(idx, 3, QTableWidgetItem(r["message"]))
                table.setItem(idx, 4, QTableWidgetItem(r["timestamp"]))
        except Exception:
            table.setRowCount(1)
            table.setItem(0, 3, QTableWidgetItem("Database initial audit trail pending..."))

        layout.addWidget(table)

        container = self.findChild(QFrame, "PageHeader").parentWidget().layout()
        container.insertWidget(2, table_frame)
