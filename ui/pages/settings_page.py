"""AEGIS Sentinel - Platform Settings Page View."""

from typing import Dict, Any
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFormLayout, QFrame, QLabel, QLineEdit, QVBoxLayout

from config.settings import settings
from config.theme import ThemeColors
from ui.pages.base_page import BasePage


class SettingsPage(BasePage):
    """Platform Administration & System Settings view."""

    def __init__(self, nav_data: Dict[str, Any], parent=None):
        super().__init__(nav_data, parent)
        self._add_settings_form()

    def _add_settings_form(self) -> None:
        """Add settings inspector form."""
        form_frame = QFrame()
        form_frame.setStyleSheet(
            f"QFrame {{ background: {ThemeColors.BG_SURFACE}; border: 1px solid {ThemeColors.BORDER_DEFAULT}; border-radius: 10px; padding: 16px; }}"
        )
        vbox = QVBoxLayout(form_frame)

        hdr = QLabel("Platform Configuration Inspector")
        hdr.setStyleSheet(f"font-size: 14px; font-weight: 700; color: {ThemeColors.TEXT_CYAN}; border: none;")
        vbox.addWidget(hdr)

        form = QFormLayout()
        form.setSpacing(12)

        config_data = settings.to_dict()
        for key, val in config_data.items():
            k_lbl = QLabel(key.upper().replace("_", " "))
            k_lbl.setStyleSheet(f"font-weight: 700; color: {ThemeColors.TEXT_SECONDARY}; border: none;")
            v_input = QLineEdit(str(val))
            v_input.setReadOnly(True)
            form.addRow(k_lbl, v_input)

        vbox.addLayout(form)

        container = self.findChild(QFrame, "PageHeader").parentWidget().layout()
        container.insertWidget(2, form_frame)
