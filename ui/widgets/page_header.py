"""AEGIS Sentinel - Page Header Widget

Standardized header section for views displaying title, subtitle, phase, and status badges.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout

from config.theme import ThemeColors
from ui.widgets.status_badge import StatusBadge


class PageHeaderWidget(QFrame):
    """Header banner component for platform views."""

    def __init__(self, title: str, description: str, phase: str, status: str, parent=None):
        super().__init__(parent)
        self.setObjectName("PageHeader")
        self.setAttribute(Qt.WA_StyledBackground, True)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        # Left Info Section
        text_layout = QVBoxLayout()
        text_layout.setSpacing(6)

        self.title_label = QLabel(title)
        self.title_label.setStyleSheet(
            f"font-size: 22px; font-weight: 800; color: {ThemeColors.TEXT_PRIMARY}; border: none;"
        )

        self.desc_label = QLabel(description)
        self.desc_label.setStyleSheet(
            f"font-size: 13px; color: {ThemeColors.TEXT_SECONDARY}; border: none;"
        )
        self.desc_label.setWordWrap(True)

        text_layout.addWidget(self.title_label)
        text_layout.addWidget(self.desc_label)

        layout.addLayout(text_layout, stretch=1)

        # Right Badges Section
        badge_layout = QHBoxLayout()
        badge_layout.setSpacing(8)

        phase_badge = StatusBadge(phase, "purple")
        status_badge = StatusBadge(status, "emerald" if "Active" in status else "cyan")

        badge_layout.addWidget(phase_badge)
        badge_layout.addWidget(status_badge)

        layout.addLayout(badge_layout)

        self.setStyleSheet(
            f"""
            QFrame#PageHeader {{
                background-color: {ThemeColors.BG_SURFACE};
                border: 1px solid {ThemeColors.BORDER_DEFAULT};
                border-radius: 10px;
            }}
            """
        )
