"""AEGIS Sentinel - Status Badge Widget

Reusable custom QLabel component representing color-coded system and phase statuses.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel

from config.theme import ThemeColors


class StatusBadge(QLabel):
    """Pill badge label with SOC dark theme accent borders."""

    def __init__(self, text: str, status_type: str = "cyan", parent=None):
        super().__init__(text, parent)
        self.status_type = status_type
        self._apply_style()

    def _apply_style(self) -> None:
        color_map = {
            "cyan": (ThemeColors.ACCENT_CYAN, "rgba(6, 182, 212, 0.15)"),
            "emerald": (ThemeColors.ACCENT_EMERALD, "rgba(16, 185, 129, 0.15)"),
            "amber": (ThemeColors.ACCENT_AMBER, "rgba(245, 158, 11, 0.15)"),
            "purple": (ThemeColors.ACCENT_PURPLE, "rgba(139, 92, 246, 0.15)"),
            "red": (ThemeColors.ACCENT_RED, "rgba(239, 68, 68, 0.15)"),
        }

        fg, bg = color_map.get(self.status_type, color_map["cyan"])

        self.setStyleSheet(
            f"""
            QLabel {{
                color: {fg};
                background-color: {bg};
                border: 1px solid {fg};
                border-radius: 12px;
                padding: 4px 12px;
                font-weight: 700;
                font-size: 11px;
                letter-spacing: 0.5px;
            }}
            """
        )
        self.setAlignment(Qt.AlignCenter)
