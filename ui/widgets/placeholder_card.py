"""AEGIS Sentinel - Placeholder Card Widget

Structured information card displaying module architecture, current status,
development phase targets, and future capabilities in SOC command center design.
"""

from typing import List
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QVBoxLayout,
    QWidget,
)

from config.theme import ThemeColors
from ui.widgets.status_badge import StatusBadge


class PlaceholderCardWidget(QFrame):
    """Modular metadata card representing module roadmap state."""

    def __init__(
        self,
        title: str,
        description: str,
        phase: str,
        status: str,
        upcoming_features: List[str],
        parent=None,
    ):
        super().__init__(parent)
        self.setObjectName("PlaceholderCard")
        self.setAttribute(Qt.WA_StyledBackground, True)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(20)

        # Header Info Row
        header_layout = QHBoxLayout()
        title_label = QLabel(f"Module Architecture: {title}")
        title_label.setStyleSheet(
            f"font-size: 16px; font-weight: 700; color: {ThemeColors.TEXT_CYAN}; border: none;"
        )
        header_layout.addWidget(title_label)
        header_layout.addStretch()

        badge = StatusBadge(status, "emerald" if "Active" in status else "cyan")
        header_layout.addWidget(badge)

        main_layout.addLayout(header_layout)

        # Description text
        desc_label = QLabel(description)
        desc_label.setStyleSheet(
            f"font-size: 13px; color: {ThemeColors.TEXT_PRIMARY}; border: none; line-height: 1.4;"
        )
        desc_label.setWordWrap(True)
        main_layout.addWidget(desc_label)

        # Phase & Status Grid Metadata
        meta_grid = QGridLayout()
        meta_grid.setHorizontalSpacing(16)
        meta_grid.setVerticalSpacing(12)

        meta_items = [
            ("Target Phase:", phase),
            ("Current Status:", status),
            ("Architecture Layer:", "Pure Native Python 3.12 / PySide6 Stack"),
            ("Database Bindings:", "SQLite Schema Ready (`aegis_sentinel.db`)"),
        ]

        for idx, (lbl, val) in enumerate(meta_items):
            row = idx // 2
            col = (idx % 2) * 2

            k_lbl = QLabel(lbl)
            k_lbl.setStyleSheet(f"font-weight: 700; color: {ThemeColors.TEXT_SECONDARY}; border: none;")
            v_lbl = QLabel(val)
            v_lbl.setStyleSheet(f"color: {ThemeColors.TEXT_PRIMARY}; border: none;")

            meta_grid.addWidget(k_lbl, row, col)
            meta_grid.addWidget(v_lbl, row, col + 1)

        main_layout.addLayout(meta_grid)

        # Upcoming Features List Section
        features_header = QLabel("Upcoming Phase Capabilities:")
        features_header.setStyleSheet(
            f"font-size: 14px; font-weight: 700; color: {ThemeColors.ACCENT_AMBER}; margin-top: 10px; border: none;"
        )
        main_layout.addWidget(features_header)

        feature_list = QListWidget()
        feature_list.setStyleSheet(
            f"""
            QListWidget {{
                background-color: {ThemeColors.BG_DARK};
                border: 1px solid {ThemeColors.BORDER_DEFAULT};
                border-radius: 6px;
                padding: 8px;
            }}
            QListWidget::item {{
                color: {ThemeColors.TEXT_PRIMARY};
                padding: 6px;
            }}
            """
        )

        for feat in upcoming_features:
            item = QListWidgetItem(f"⚡  {feat}")
            feature_list.addItem(item)

        main_layout.addWidget(feature_list)

        self.setStyleSheet(
            f"""
            QFrame#PlaceholderCard {{
                background-color: {ThemeColors.BG_SURFACE};
                border: 1px solid {ThemeColors.BORDER_DEFAULT};
                border-radius: 10px;
            }}
            """
        )
