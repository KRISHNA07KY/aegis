"""AEGIS Sentinel - Navigation Sidebar Component

Collapsible vertical navigation bar with active selection highlighting, icon support,
and signal emission for stacked page switching.
"""

from typing import Dict, List, Optional
from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from config.constants import NAVIGATION_ITEMS, APP_NAME
from config.theme import ThemeColors
from utils.resource_loader import ResourceLoader


class SidebarItemWidget(QPushButton):
    """Custom sidebar navigation button with active state styling."""

    def __init__(self, page_id: str, title: str, icon_name: str, parent=None):
        super().__init__(parent)
        self.page_id = page_id
        self.full_title = title
        self.is_collapsed = False

        self.setText(f"  {title}")
        self.setIcon(ResourceLoader.load_icon(icon_name))
        self.setIconSize(QSize(18, 18))
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(42)

        self._update_style(False)

    def set_collapsed(self, collapsed: bool) -> None:
        """Toggle text visibility when collapsed."""
        self.is_collapsed = collapsed
        if collapsed:
            self.setText("")
            self.setToolTip(self.full_title)
        else:
            self.setText(f"  {self.full_title}")
            self.setToolTip("")

    def _update_style(self, checked: bool) -> None:
        if checked:
            self.setStyleSheet(
                f"""
                QPushButton {{
                    background-color: {ThemeColors.BG_SURFACE};
                    color: {ThemeColors.ACCENT_CYAN};
                    border: none;
                    border-left: 4px solid {ThemeColors.ACCENT_CYAN};
                    border-radius: 0px;
                    text-align: left;
                    padding-left: 14px;
                    font-weight: 700;
                    font-size: 13px;
                }}
                """
            )
        else:
            self.setStyleSheet(
                f"""
                QPushButton {{
                    background-color: transparent;
                    color: {ThemeColors.TEXT_SECONDARY};
                    border: none;
                    border-left: 4px solid transparent;
                    border-radius: 0px;
                    text-align: left;
                    padding-left: 14px;
                    font-weight: 500;
                    font-size: 13px;
                }}
                QPushButton:hover {{
                    background-color: {ThemeColors.BG_SURFACE_HOVER};
                    color: {ThemeColors.TEXT_PRIMARY};
                    border-left: 4px solid {ThemeColors.BORDER_DEFAULT};
                }}
                """
            )

    def setChecked(self, checked: bool) -> None:
        super().setChecked(checked)
        self._update_style(checked)


class Sidebar(QFrame):
    """Vertical collapsible command navigation bar."""

    page_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.is_collapsed = False
        self.buttons: Dict[str, SidebarItemWidget] = {}

        self._setup_ui()

    def _setup_ui(self) -> None:
        self.setFixedWidth(260)
        self.setStyleSheet(
            f"""
            QFrame#Sidebar {{
                background-color: {ThemeColors.BG_SIDEBAR};
                border-right: 1px solid {ThemeColors.BORDER_DEFAULT};
            }}
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header Section with App Brand & Collapse Button
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(16, 16, 12, 16)

        self.brand_icon = QLabel("🛡️")
        self.brand_icon.setStyleSheet("font-size: 20px; border: none; background: transparent;")

        self.brand_title = QLabel(APP_NAME.upper())
        self.brand_title.setStyleSheet(
            f"font-weight: 800; font-size: 15px; letter-spacing: 1px; color: {ThemeColors.TEXT_PRIMARY}; border: none; background: transparent;"
        )

        self.toggle_btn = QPushButton("◀")
        self.toggle_btn.setFixedSize(28, 28)
        self.toggle_btn.setCursor(Qt.PointingHandCursor)
        self.toggle_btn.setToolTip("Toggle Sidebar Width")
        self.toggle_btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {ThemeColors.BG_SURFACE};
                color: {ThemeColors.TEXT_SECONDARY};
                border: 1px solid {ThemeColors.BORDER_DEFAULT};
                border-radius: 4px;
                font-weight: bold;
                padding: 0px;
            }}
            QPushButton:hover {{
                color: {ThemeColors.ACCENT_CYAN};
                border-color: {ThemeColors.ACCENT_CYAN};
            }}
            """
        )
        self.toggle_btn.clicked.connect(self.toggle_collapse)

        header_layout.addWidget(self.brand_icon)
        header_layout.addWidget(self.brand_title)
        header_layout.addStretch()
        header_layout.addWidget(self.toggle_btn)

        layout.addWidget(header_widget)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"color: {ThemeColors.BORDER_DEFAULT}; background-color: {ThemeColors.BORDER_DEFAULT};")
        layout.addWidget(sep)

        # Navigation Menu List
        menu_widget = QWidget()
        menu_layout = QVBoxLayout(menu_widget)
        menu_layout.setContentsMargins(0, 8, 0, 8)
        menu_layout.setSpacing(2)

        for nav in NAVIGATION_ITEMS:
            btn = SidebarItemWidget(nav["id"], nav["title"], nav["icon_name"])
            btn.clicked.connect(lambda checked=False, pid=nav["id"]: self._on_item_clicked(pid))
            menu_layout.addWidget(btn)
            self.buttons[nav["id"]] = btn

        menu_layout.addStretch()
        layout.addWidget(menu_widget)

        # Default select dashboard
        if "dashboard" in self.buttons:
            self.select_page("dashboard")

    def toggle_collapse(self) -> None:
        """Toggle sidebar between expanded (260px) and collapsed (64px) modes."""
        self.is_collapsed = not self.is_collapsed
        new_width = 64 if self.is_collapsed else 260
        self.setFixedWidth(new_width)

        self.brand_title.setVisible(not self.is_collapsed)
        self.toggle_btn.setText("▶" if self.is_collapsed else "◀")

        for btn in self.buttons.values():
            btn.set_collapsed(self.is_collapsed)

    def _on_item_clicked(self, page_id: str) -> None:
        self.select_page(page_id)
        self.page_changed.emit(page_id)

    def select_page(self, page_id: str, emit_signal: bool = False) -> None:
        """Programmatically highlight selected item and optionally emit page_changed signal."""
        for pid, btn in self.buttons.items():
            btn.setChecked(pid == page_id)
        if emit_signal:
            self.page_changed.emit(page_id)

    def apply_role_permissions(self, allowed_module_ids: List[str]) -> None:
        """Show or hide sidebar navigation items based on active role permissions."""
        first_visible: Optional[str] = None
        for pid, btn in self.buttons.items():
            is_allowed = pid in allowed_module_ids
            btn.setVisible(is_allowed)
            if is_allowed and not first_visible:
                first_visible = pid

        if first_visible:
            self.select_page(first_visible, emit_signal=True)
