"""Reusable live-data page components used by operational intelligence views."""

from typing import Any, Dict, List

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QHeaderView, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout

from config.theme import ThemeColors
from services.intelligence_service import IntelligenceService
from ui.pages.base_page import BasePage


class LiveDataPage(BasePage):
    """A database-backed view with a refreshable, bounded intelligence table."""

    source = "messages"
    panel_title = "Live intelligence records"
    action_label = ""

    def __init__(self, nav_data: Dict[str, Any], parent=None):
        super().__init__(nav_data, parent)
        self.card.hide()
        self._add_live_panel()

    def _add_live_panel(self) -> None:
        panel = QFrame()
        panel.setStyleSheet(f"QFrame {{ background: {ThemeColors.BG_SURFACE}; border: 1px solid {ThemeColors.BORDER_DEFAULT}; border-radius: 10px; padding: 16px; }}")
        layout = QVBoxLayout(panel)
        title_row = QHBoxLayout()
        title = QLabel(self.panel_title)
        title.setStyleSheet(f"font-size: 14px; font-weight: 700; color: {ThemeColors.TEXT_CYAN}; border: none;")
        self.summary_label = QLabel()
        self.summary_label.setStyleSheet(f"color: {ThemeColors.TEXT_SECONDARY}; border: none;")
        refresh = QPushButton("Refresh")
        refresh.clicked.connect(self.refresh_data)
        title_row.addWidget(title); title_row.addStretch(); title_row.addWidget(self.summary_label)
        if self.action_label:
            action = QPushButton(self.action_label)
            action.setProperty("primary", "true")
            action.clicked.connect(self.run_primary_action)
            title_row.addWidget(action)
        title_row.addWidget(refresh)
        layout.addLayout(title_row)
        self.table = QTableWidget()
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setStyleSheet(f"QTableWidget {{ background: {ThemeColors.BG_DARK}; color: {ThemeColors.TEXT_PRIMARY}; border: 1px solid {ThemeColors.BORDER_DEFAULT}; }} QHeaderView::section {{ background: {ThemeColors.BG_SURFACE_HOVER}; color: {ThemeColors.TEXT_CYAN}; font-weight: bold; padding: 6px; border: none; }}")
        layout.addWidget(self.table)
        container = self.findChild(QFrame, "PageHeader").parentWidget().layout()
        container.insertWidget(2, panel)
        self.refresh_data()

    def refresh_data(self) -> None:
        columns, rows = IntelligenceService.fetch_rows(self.source)
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels([column.replace("_", " ").upper() for column in columns])
        self.table.setRowCount(len(rows))
        for row_index, row in enumerate(rows):
            for column_index, column in enumerate(columns):
                value = row.get(column, "")
                text = "" if value is None else str(value)
                if len(text) > 110:
                    text = text[:107] + "..."
                self.table.setItem(row_index, column_index, QTableWidgetItem(text))
        self.summary_label.setText(f"{len(rows)} latest records")

    def run_primary_action(self) -> None:
        """Override in pages that provide a mutation workflow."""
