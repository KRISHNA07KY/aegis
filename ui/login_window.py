"""AEGIS Sentinel - Login Window Interface

Frameless/styled PySide6 authentication dialog displaying brand assets, credential inputs,
password visibility toggle, error feedback labels, and session initiation.
"""

from typing import Dict, Any, Optional
from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from config.constants import APP_NAME, APP_SUBTITLE, APP_VERSION
from config.logger import get_logger
from config.theme import ThemeColors
from services.auth_service import AuthService
from services.session_service import session_service

logger = get_logger()


class LoginWindow(QWidget):
    """AEGIS Sentinel Desktop Authentication Screen."""

    login_success = Signal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("LoginWindow")
        self._setup_window()
        self._setup_ui()
        logger.info("LoginWindow initialized.")

    def _setup_window(self) -> None:
        self.setWindowTitle(f"{APP_NAME} - Authentication")
        self.setFixedSize(480, 560)
        self.setWindowFlags(Qt.Window | Qt.CustomizeWindowHint | Qt.WindowCloseButtonHint)
        self.setStyleSheet(
            f"""
            QWidget#LoginWindow {{
                background-color: {ThemeColors.BG_DARK};
            }}
            """
        )

    def _setup_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(36, 40, 36, 36)
        main_layout.setSpacing(16)

        # Brand Header Card
        header_box = QVBoxLayout()
        header_box.setSpacing(4)
        header_box.setAlignment(Qt.AlignCenter)

        shield = QLabel("🛡️")
        shield.setStyleSheet("font-size: 48px; border: none; background: transparent;")
        shield.setAlignment(Qt.AlignCenter)
        header_box.addWidget(shield)

        title = QLabel(APP_NAME.upper())
        title.setStyleSheet(
            f"font-size: 24px; font-weight: 900; letter-spacing: 2px; color: {ThemeColors.TEXT_PRIMARY}; border: none;"
        )
        title.setAlignment(Qt.AlignCenter)
        header_box.addWidget(title)

        subtitle = QLabel(APP_SUBTITLE)
        subtitle.setStyleSheet(
            f"font-size: 11px; font-weight: 600; color: {ThemeColors.ACCENT_CYAN}; border: none;"
        )
        subtitle.setWordWrap(True)
        subtitle.setAlignment(Qt.AlignCenter)
        header_box.addWidget(subtitle)

        main_layout.addLayout(header_box)
        main_layout.addSpacing(8)

        # Form Card Container
        form_card = QFrame()
        form_card.setObjectName("FormCard")
        form_card.setStyleSheet(
            f"""
            QFrame#FormCard {{
                background-color: {ThemeColors.BG_SURFACE};
                border: 1px solid {ThemeColors.BORDER_DEFAULT};
                border-radius: 12px;
                padding: 20px;
            }}
            """
        )
        form_layout = QVBoxLayout(form_card)
        form_layout.setSpacing(14)

        # Username Input
        user_lbl = QLabel("USERNAME")
        user_lbl.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {ThemeColors.TEXT_SECONDARY}; border: none;")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter username (e.g. admin)")
        self.username_input.setFixedHeight(38)
        self.username_input.setText("admin")  # Default placeholder prefill for convenience

        form_layout.addWidget(user_lbl)
        form_layout.addWidget(self.username_input)

        # Password Input with Toggle
        pass_lbl = QLabel("PASSWORD")
        pass_lbl.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {ThemeColors.TEXT_SECONDARY}; border: none;")

        pass_box = QHBoxLayout()
        pass_box.setSpacing(4)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFixedHeight(38)
        self.password_input.setText("Admin@123")  # Default prefill for convenience

        self.toggle_pass_btn = QPushButton("👁️")
        self.toggle_pass_btn.setFixedSize(38, 38)
        self.toggle_pass_btn.setCursor(Qt.PointingHandCursor)
        self.toggle_pass_btn.setToolTip("Show/Hide Password")
        self.toggle_pass_btn.clicked.connect(self._toggle_password_visibility)

        pass_box.addWidget(self.password_input)
        pass_box.addWidget(self.toggle_pass_btn)

        form_layout.addWidget(pass_lbl)
        form_layout.addLayout(pass_box)

        # Remember Username & Forgot Options
        opts_box = QHBoxLayout()
        self.remember_cb = QCheckBox("Remember username")
        self.remember_cb.setStyleSheet(f"color: {ThemeColors.TEXT_SECONDARY}; font-size: 12px; border: none;")
        opts_box.addWidget(self.remember_cb)
        form_layout.addLayout(opts_box)

        # Error Message Display Label
        self.error_label = QLabel()
        self.error_label.setStyleSheet(
            f"color: {ThemeColors.ACCENT_RED}; font-size: 12px; font-weight: 600; border: none; background: transparent;"
        )
        self.error_label.setWordWrap(True)
        self.error_label.setVisible(False)
        form_layout.addWidget(self.error_label)

        # Action Buttons
        btn_box = QHBoxLayout()
        btn_box.setSpacing(12)

        self.exit_btn = QPushButton("Exit")
        self.exit_btn.setFixedHeight(40)
        self.exit_btn.setCursor(Qt.PointingHandCursor)
        self.exit_btn.clicked.connect(self.close)

        self.login_btn = QPushButton("AUTHENTICATE")
        self.login_btn.setProperty("primary", "true")
        self.login_btn.setFixedHeight(40)
        self.login_btn.setCursor(Qt.PointingHandCursor)
        self.login_btn.clicked.connect(self._on_login_clicked)

        btn_box.addWidget(self.exit_btn)
        btn_box.addWidget(self.login_btn)

        form_layout.addLayout(btn_box)

        main_layout.addWidget(form_card)

        # Footer Version
        footer_lbl = QLabel(f"AEGIS Sentinel Security v{APP_VERSION}")
        footer_lbl.setStyleSheet(f"font-size: 10px; color: {ThemeColors.TEXT_MUTED}; border: none;")
        footer_lbl.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(footer_lbl)

        # Enter key triggers login
        self.password_input.returnPressed.connect(self._on_login_clicked)
        self.username_input.returnPressed.connect(self._on_login_clicked)

    def _toggle_password_visibility(self) -> None:
        """Toggle password echo mode between Password and Normal."""
        if self.password_input.echoMode() == QLineEdit.Password:
            self.password_input.setEchoMode(QLineEdit.Normal)
            self.toggle_pass_btn.setText("🔒")
        else:
            self.password_input.setEchoMode(QLineEdit.Password)
            self.toggle_pass_btn.setText("👁️")

    def _on_login_clicked(self) -> None:
        """Handle login authentication attempt."""
        username = self.username_input.text().strip()
        password = self.password_input.text()

        self.error_label.setVisible(False)

        success, message, user_dict = AuthService.authenticate_user(username, password)

        if not success or not user_dict:
            self.error_label.setText(f"⚠️ {message}")
            self.error_label.setVisible(True)
            return

        # Start session
        session_service.create_session(user_dict)
        self.login_success.emit(user_dict)
        self.close()
