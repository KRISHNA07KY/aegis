"""AEGIS Sentinel - Executive Dashboard Page View."""

from typing import Dict, Any
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from config.theme import ThemeColors
from services.intelligence_service import IntelligenceService
from ui.pages.base_page import BasePage


class DashboardPage(BasePage):
    """Executive Command Dashboard page view."""

    def __init__(self, nav_data: Dict[str, Any], parent=None):
        super().__init__(nav_data, parent)
        self._add_stat_cards()

    def _add_stat_cards(self) -> None:
        """Add SOC command metric summary cards to the dashboard page."""
        layout = self.layout().findChild(QVBoxLayout)
        # Access container layout inside scroll area
        scroll = self.findChild(QWidget)

        stats_frame = QFrame()
        stats_frame.setAttribute(Qt.WA_StyledBackground, True)
        stats_frame.setStyleSheet(
            f"QFrame {{ background: {ThemeColors.BG_SURFACE}; border: 1px solid {ThemeColors.BORDER_DEFAULT}; border-radius: 10px; padding: 16px; }}"
        )
        grid = QGridLayout(stats_frame)
        grid.setSpacing(16)

        metrics = IntelligenceService.overview_metrics()
        network = IntelligenceService.network_summary()
        stat_items = [
            ("REGISTERED COMPLAINTS", str(metrics["complaints"]), ThemeColors.ACCENT_CYAN),
            ("ACTIVE INVESTIGATIONS", str(metrics["investigations"]), ThemeColors.ACCENT_BLUE),
            ("NETWORK COMPONENTS", str(network["components"]), ThemeColors.ACCENT_PURPLE),
            ("IMPORTED TRANSACTIONS", str(metrics["transactions"]), ThemeColors.ACCENT_EMERALD),
        ]

        for idx, (title, value, color) in enumerate(stat_items):
            box = QFrame()
            box.setStyleSheet(
                f"background: {ThemeColors.BG_DARK}; border: 1px solid {ThemeColors.BORDER_DEFAULT}; border-radius: 8px; padding: 12px;"
            )
            vbox = QVBoxLayout(box)
            vbox.setSpacing(4)

            t_lbl = QLabel(title)
            t_lbl.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {ThemeColors.TEXT_SECONDARY}; border: none;")
            v_lbl = QLabel(value)
            v_lbl.setStyleSheet(f"font-size: 18px; font-weight: 800; color: {color}; border: none;")

            vbox.addWidget(t_lbl)
            vbox.addWidget(v_lbl)

            grid.addWidget(box, 0, idx)

        # Insert stats right below header
        container = self.findChild(QFrame, "PageHeader").parentWidget().layout()
        container.insertWidget(1, stats_frame)
