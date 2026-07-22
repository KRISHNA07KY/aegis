"""AEGIS Sentinel - Base View Page

Base class for platform content views providing standard page layout,
header banner, and modular card placement.
"""

from typing import Dict, List, Any
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QScrollArea, QVBoxLayout, QWidget

from config.theme import ThemeColors
from ui.widgets.page_header import PageHeaderWidget
from ui.widgets.placeholder_card import PlaceholderCardWidget


class BasePage(QWidget):
    """Abstract view page wrapper for AEGIS Sentinel stacked views."""

    def __init__(self, nav_data: Dict[str, Any], parent=None):
        super().__init__(parent)
        self.nav_data = nav_data
        self._setup_ui()

    def _setup_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Scroll Area container for responsive layouts
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(24, 24, 24, 24)
        container_layout.setSpacing(20)

        # Header Banner
        self.header = PageHeaderWidget(
            title=self.nav_data["title"],
            description=self.nav_data["description"],
            phase=self.nav_data["phase"],
            status=self.nav_data["status"],
        )
        container_layout.addWidget(self.header)

        # Content Card
        self.card = PlaceholderCardWidget(
            title=self.nav_data["title"],
            description=self.nav_data["description"],
            phase=self.nav_data["phase"],
            status=self.nav_data["status"],
            upcoming_features=self.nav_data["upcoming_features"],
        )
        container_layout.addWidget(self.card)
        container_layout.addStretch()

        scroll.setWidget(container)
        main_layout.addWidget(scroll)
