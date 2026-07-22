"""AEGIS Sentinel - Main Application Window

Master Command Center UI window integrating left vertical navigation sidebar, top toolbar,
profile header panel, central stacked page view manager, and bottom status bar.
"""

import datetime
from typing import Dict, Type, Optional, Any
from PySide6.QtCore import QSize, Qt, QTimer, Signal
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSizePolicy,
    QStackedWidget,
    QStatusBar,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from config.constants import NAVIGATION_ITEMS, APP_NAME, APP_SUBTITLE, APP_VERSION
from config.logger import get_logger
from config.settings import settings
from config.theme import ThemeColors
from database.database import db_manager
from services.permission_service import PermissionService
from services.session_service import session_service
from ui.pages import (
    AuditLogsPage,
    BasePage,
    ComplaintsPage,
    CounterfeitPage,
    DashboardPage,
    DatasetManagerPage,
    FraudNetworkPage,
    GeoCrimePage,
    InvestigationsPage,
    MoneyMulePage,
    ReportsPage,
    SettingsPage,
    UserManagementPage,
)
from ui.sidebar import Sidebar

logger = get_logger()


class MainWindow(QMainWindow):
    """AEGIS Sentinel Primary Desktop Shell."""

    logout_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.page_instances: Dict[str, QWidget] = {}
        self.current_user: Optional[Dict[str, Any]] = None

        self._setup_window_geometry()
        self._create_ui_layout()
        self._setup_toolbar()
        self._setup_statusbar()

        logger.info("Main Window initialization completed.")

    def _setup_window_geometry(self) -> None:
        self.setWindowTitle(settings.window.title)
        self.resize(settings.window.default_width, settings.window.default_height)
        self.setMinimumSize(settings.window.min_width, settings.window.min_height)

    def _create_ui_layout(self) -> None:
        """Create Central Widget, Sidebar, and QStackedWidget content area."""
        central_widget = QWidget(self)
        central_widget.setObjectName("CentralWidget")
        self.setCentralWidget(central_widget)

        main_hlayout = QHBoxLayout(central_widget)
        main_hlayout.setContentsMargins(0, 0, 0, 0)
        main_hlayout.setSpacing(0)

        # 1. Left Navigation Sidebar
        self.sidebar = Sidebar()
        main_hlayout.addWidget(self.sidebar)

        # 2. Right Stacked Page Content Area
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet(f"background-color: {ThemeColors.BG_DARK};")
        main_hlayout.addWidget(self.stacked_widget, stretch=1)

        # Initialize and register all views in stacked widget
        page_map: Dict[str, Type[BasePage]] = {
            "dashboard": DashboardPage,
            "dataset_manager": DatasetManagerPage,
            "investigations": InvestigationsPage,
            "complaints": ComplaintsPage,
            "fraud_network": FraudNetworkPage,
            "money_mule": MoneyMulePage,
            "counterfeit": CounterfeitPage,
            "geocrime": GeoCrimePage,
            "reports": ReportsPage,
            "user_management": UserManagementPage,
            "audit_logs": AuditLogsPage,
            "settings": SettingsPage,
        }

        for nav in NAVIGATION_ITEMS:
            pid = nav["id"]
            page_class = page_map.get(pid, BasePage)
            page_inst = page_class(nav_data=nav)
            self.stacked_widget.addWidget(page_inst)
            self.page_instances[pid] = page_inst

        self.sidebar.page_changed.connect(self.switch_page)

    def _setup_toolbar(self) -> None:
        """Create top application command toolbar with Profile Panel."""
        toolbar = QToolBar("Command Toolbar")
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(16, 16))
        self.addToolBar(Qt.TopToolBarArea, toolbar)

        # Title Label in toolbar
        title_label = QLabel(f"  {APP_NAME.upper()}  |  PUBLIC SAFETY COMMAND")
        title_label.setStyleSheet(
            f"font-weight: 800; font-size: 13px; color: {ThemeColors.ACCENT_CYAN}; letter-spacing: 1px;"
        )
        toolbar.addWidget(title_label)

        # Spacer
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        toolbar.addWidget(spacer)

        # Profile Header Panel (Top Right)
        profile_widget = QWidget()
        profile_layout = QHBoxLayout(profile_widget)
        profile_layout.setContentsMargins(0, 0, 8, 0)
        profile_layout.setSpacing(10)

        self.user_info_label = QLabel("👤 User: guest")
        self.user_info_label.setStyleSheet(
            f"font-weight: 700; color: {ThemeColors.TEXT_PRIMARY}; font-size: 12px;"
        )

        self.role_badge = QLabel("GUEST")
        self.role_badge.setStyleSheet(
            f"background: rgba(6, 182, 212, 0.15); color: {ThemeColors.ACCENT_CYAN}; border: 1px solid {ThemeColors.ACCENT_CYAN}; border-radius: 4px; padding: 2px 8px; font-weight: 800; font-size: 10px;"
        )

        self.logout_btn = QPushButton("🚪 Logout")
        self.logout_btn.setFixedSize(85, 28)
        self.logout_btn.setCursor(Qt.PointingHandCursor)
        self.logout_btn.setToolTip("End active session and lock application")
        self.logout_btn.clicked.connect(self._on_logout_clicked)
        self.logout_btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {ThemeColors.BG_SURFACE};
                color: {ThemeColors.ACCENT_RED};
                border: 1px solid {ThemeColors.ACCENT_RED};
                border-radius: 4px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {ThemeColors.ACCENT_RED};
                color: {ThemeColors.TEXT_PRIMARY};
            }}
            """
        )

        profile_layout.addWidget(self.user_info_label)
        profile_layout.addWidget(self.role_badge)
        profile_layout.addWidget(self.logout_btn)

        toolbar.addWidget(profile_widget)

    def _setup_statusbar(self) -> None:
        """Create bottom status bar with real-time indicators."""
        status_bar = QStatusBar()
        self.setStatusBar(status_bar)

        # System Status Label
        self.sys_label = QLabel("SYSTEM: READY")
        self.sys_label.setStyleSheet(f"color: {ThemeColors.ACCENT_EMERALD}; font-weight: bold; margin-left: 8px;")
        status_bar.addWidget(self.sys_label)

        # DB Path Indicator
        self.db_label = QLabel(f"DATABASE: {settings.database.db_path.name}")
        self.db_label.setStyleSheet(f"color: {ThemeColors.TEXT_SECONDARY}; margin-left: 16px;")
        status_bar.addWidget(self.db_label)

        # Realtime Clock on Right
        self.clock_label = QLabel()
        self.clock_label.setStyleSheet(f"color: {ThemeColors.TEXT_CYAN}; font-weight: 600; margin-right: 12px;")
        status_bar.addPermanentWidget(self.clock_label)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_clock)
        self.timer.start(1000)
        self._update_clock()

    def _update_clock(self) -> None:
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.clock_label.setText(f"🕒 {now_str}")

    def load_user_session(self, user_dict: Dict[str, Any]) -> None:
        """Apply authenticated user profile and filter navigation sidebar via RBAC."""
        self.current_user = user_dict

        self.user_info_label.setText(f"👤 {user_dict['full_name']} ({user_dict['username']})")
        self.role_badge.setText(user_dict["role"].upper())

        allowed_modules = PermissionService.get_allowed_modules_for_role(user_dict["role"])
        self.sidebar.apply_role_permissions(allowed_modules)

        # If User Management view is loaded, refresh user list
        if "user_management" in self.page_instances:
            um_page = self.page_instances["user_management"]
            if hasattr(um_page, "load_users"):
                um_page.load_users()

        logger.info(f"Loaded session for '{user_dict['username']}' with role '{user_dict['role']}'.")

    def switch_page(self, page_id: str) -> None:
        """Switch central active stacked page."""
        if page_id in self.page_instances:
            page_widget = self.page_instances[page_id]
            self.stacked_widget.setCurrentWidget(page_widget)
            logger.info(f"Navigated to page: '{page_id}'")

    def _on_logout_clicked(self) -> None:
        """Handle logout button click."""
        session_service.close_session()
        logger.info("User logged out. Returning to Login Window.")
        self.logout_requested.emit()
        self.close()
