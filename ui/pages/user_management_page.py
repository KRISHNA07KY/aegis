"""AEGIS Sentinel - User Administration Page View

Provides Administrator user management tools: user account table, searching/filtering,
adding new users, editing roles/details, account deactivation, and password resets.
"""

from typing import Dict, List, Optional, Any
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from config.theme import ThemeColors
from services.permission_service import PermissionService
from services.user_service import UserService
from ui.pages.base_page import BasePage
from ui.widgets.status_badge import StatusBadge


class UserDialog(QDialog):
    """Dialog for creating new users or updating existing user details."""

    def __init__(self, user_data: Optional[Dict[str, Any]] = None, parent=None):
        super().__init__(parent)
        self.user_data = user_data
        self.is_edit_mode = user_data is not None
        self._setup_ui()

    def _setup_ui(self) -> None:
        title = "Edit User Account" if self.is_edit_mode else "Provision New User"
        self.setWindowTitle(title)
        self.setFixedWidth(420)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        header = QLabel(title)
        header.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {ThemeColors.TEXT_CYAN};")
        layout.addWidget(header)

        form = QFormLayout()
        form.setSpacing(12)

        self.username_input = QLineEdit()
        self.full_name_input = QLineEdit()
        self.email_input = QLineEdit()
        self.role_combo = QComboBox()
        self.role_combo.addItems(PermissionService.get_available_roles())

        if self.is_edit_mode and self.user_data:
            self.username_input.setText(self.user_data["username"])
            self.username_input.setReadOnly(True)
            self.full_name_input.setText(self.user_data["full_name"])
            self.email_input.setText(self.user_data["email"])
            idx = self.role_combo.findText(self.user_data["role_name"])
            if idx >= 0:
                self.role_combo.setCurrentIndex(idx)
        else:
            self.password_input = QLineEdit()
            self.password_input.setEchoMode(QLineEdit.Password)
            form.addRow("Password:", self.password_input)

        form.addRow("Username:", self.username_input)
        form.addRow("Full Name:", self.full_name_input)
        form.addRow("Email:", self.email_input)
        form.addRow("Assigned Role:", self.role_combo)

        layout.addLayout(form)

        # Buttons
        btn_box = QHBoxLayout()
        btn_box.setSpacing(12)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("Save Account" if self.is_edit_mode else "Create Account")
        save_btn.setProperty("primary", "true")
        save_btn.clicked.connect(self._on_save_clicked)

        btn_box.addWidget(cancel_btn)
        btn_box.addWidget(save_btn)
        layout.addLayout(btn_box)

    def _on_save_clicked(self) -> None:
        username = self.username_input.text().strip()
        full_name = self.full_name_input.text().strip()
        email = self.email_input.text().strip()
        role_name = self.role_combo.currentText()

        if self.is_edit_mode and self.user_data:
            success, msg = UserService.update_user(
                self.user_data["id"], full_name, email, role_name
            )
        else:
            password = self.password_input.text()
            success, msg = UserService.create_user(
                username, full_name, email, password, role_name
            )

        if success:
            QMessageBox.information(self, "Success", msg)
            self.accept()
        else:
            QMessageBox.warning(self, "Validation Error", msg)


class ResetPasswordDialog(QDialog):
    """Dialog for resetting a user's password."""

    def __init__(self, user_id: int, username: str, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.username = username
        self._setup_ui()

    def _setup_ui(self) -> None:
        self.setWindowTitle(f"Reset Password - {self.username}")
        self.setFixedWidth(380)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        header = QLabel(f"Reset Password for '{self.username}'")
        header.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {ThemeColors.ACCENT_AMBER};")
        layout.addWidget(header)

        form = QFormLayout()
        self.new_pass_input = QLineEdit()
        self.new_pass_input.setEchoMode(QLineEdit.Password)
        self.confirm_pass_input = QLineEdit()
        self.confirm_pass_input.setEchoMode(QLineEdit.Password)

        form.addRow("New Password:", self.new_pass_input)
        form.addRow("Confirm Password:", self.confirm_pass_input)
        layout.addLayout(form)

        btn_box = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("Reset Password")
        save_btn.setProperty("primary", "true")
        save_btn.clicked.connect(self._on_reset)

        btn_box.addWidget(cancel_btn)
        btn_box.addWidget(save_btn)
        layout.addLayout(btn_box)

    def _on_reset(self) -> None:
        p1 = self.new_pass_input.text()
        p2 = self.confirm_pass_input.text()

        if p1 != p2:
            QMessageBox.warning(self, "Mismatch", "Passwords do not match.")
            return

        success, msg = UserService.reset_password(self.user_id, p1)
        if success:
            QMessageBox.information(self, "Password Reset", msg)
            self.accept()
        else:
            QMessageBox.warning(self, "Error", msg)


class UserManagementPage(BasePage):
    """User Administration & Role Management Console View."""

    def __init__(self, nav_data: Dict[str, Any], parent=None):
        super().__init__(nav_data, parent)
        self._add_user_management_panel()

    def _add_user_management_panel(self) -> None:
        """Construct filter bar and user table inside page container."""
        panel_frame = QFrame()
        panel_frame.setStyleSheet(
            f"QFrame {{ background: {ThemeColors.BG_SURFACE}; border: 1px solid {ThemeColors.BORDER_DEFAULT}; border-radius: 10px; padding: 16px; }}"
        )
        layout = QVBoxLayout(panel_frame)
        layout.setSpacing(16)

        # Filter & Action Control Bar
        bar_layout = QHBoxLayout()
        bar_layout.setSpacing(12)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search username, name, email...")
        self.search_input.setFixedWidth(260)
        self.search_input.textChanged.connect(self.load_users)

        self.role_filter = QComboBox()
        self.role_filter.addItem("ALL ROLES", "ALL")
        for r in PermissionService.get_available_roles():
            self.role_filter.addItem(r.upper(), r)
        self.role_filter.currentIndexChanged.connect(self.load_users)

        self.status_filter = QComboBox()
        self.status_filter.addItems(["ALL STATUS", "ACTIVE", "DEACTIVATED"])
        self.status_filter.currentIndexChanged.connect(self.load_users)

        self.add_user_btn = QPushButton("➕ Provision User")
        self.add_user_btn.setProperty("primary", "true")
        self.add_user_btn.setCursor(Qt.PointingHandCursor)
        self.add_user_btn.clicked.connect(self._open_add_user_dialog)

        self.refresh_btn = QPushButton("🔄 Refresh")
        self.refresh_btn.setCursor(Qt.PointingHandCursor)
        self.refresh_btn.clicked.connect(self.load_users)

        bar_layout.addWidget(self.search_input)
        bar_layout.addWidget(self.role_filter)
        bar_layout.addWidget(self.status_filter)
        bar_layout.addStretch()
        bar_layout.addWidget(self.add_user_btn)
        bar_layout.addWidget(self.refresh_btn)

        layout.addLayout(bar_layout)

        # Table Widget
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Username", "Full Name", "Email", "Assigned Role", "Status", "Created At", "Actions"]
        )
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setStyleSheet(
            f"""
            QTableWidget {{
                background-color: {ThemeColors.BG_DARK};
                gridline-color: {ThemeColors.BORDER_DEFAULT};
                color: {ThemeColors.TEXT_PRIMARY};
                border: 1px solid {ThemeColors.BORDER_DEFAULT};
                border-radius: 6px;
            }}
            QHeaderView::section {{
                background-color: {ThemeColors.BG_SURFACE_HOVER};
                color: {ThemeColors.TEXT_CYAN};
                font-weight: bold;
                padding: 6px;
                border: none;
            }}
            """
        )
        layout.addWidget(self.table)

        # Insert panel into main scroll container layout
        container = self.findChild(QFrame, "PageHeader").parentWidget().layout()
        container.insertWidget(2, panel_frame)

        self.load_users()

    def load_users(self) -> None:
        """Load user accounts matching search/filter criteria into table."""
        q = self.search_input.text()
        role_data = self.role_filter.currentData() or "ALL"
        status_txt = self.status_filter.currentText()
        status_val = status_txt if status_txt != "ALL STATUS" else "ALL"

        users = UserService.search_users(q, role_data, status_val)
        self.table.setRowCount(len(users))

        for row_idx, user in enumerate(users):
            self.table.setItem(row_idx, 0, QTableWidgetItem(str(user["id"])))
            self.table.setItem(row_idx, 1, QTableWidgetItem(user["username"]))
            self.table.setItem(row_idx, 2, QTableWidgetItem(user["full_name"]))
            self.table.setItem(row_idx, 3, QTableWidgetItem(user["email"]))
            self.table.setItem(row_idx, 4, QTableWidgetItem(user["role_name"]))
            self.table.setItem(row_idx, 5, QTableWidgetItem(user["status"]))
            self.table.setItem(row_idx, 6, QTableWidgetItem(str(user["created_at"])))

            # Actions Cell
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(4, 2, 4, 2)
            actions_layout.setSpacing(6)

            edit_btn = QPushButton("✏️ Edit")
            edit_btn.setFixedSize(60, 26)
            edit_btn.clicked.connect(lambda _, u=user: self._open_edit_user_dialog(u))

            toggle_btn = QPushButton("🚫 Deactivate" if user["status"] == "ACTIVE" else "🟢 Activate")
            toggle_btn.setFixedSize(90, 26)
            toggle_btn.clicked.connect(lambda _, uid=user["id"]: self._on_toggle_status(uid))

            reset_btn = QPushButton("🔑 Reset")
            reset_btn.setFixedSize(65, 26)
            reset_btn.clicked.connect(lambda _, uid=user["id"], un=user["username"]: self._open_reset_password_dialog(uid, un))

            actions_layout.addWidget(edit_btn)
            actions_layout.addWidget(toggle_btn)
            actions_layout.addWidget(reset_btn)

            self.table.setCellWidget(row_idx, 7, actions_widget)

    def _open_add_user_dialog(self) -> None:
        dlg = UserDialog(parent=self)
        if dlg.exec() == QDialog.Accepted:
            self.load_users()

    def _open_edit_user_dialog(self, user_data: Dict[str, Any]) -> None:
        dlg = UserDialog(user_data=user_data, parent=self)
        if dlg.exec() == QDialog.Accepted:
            self.load_users()

    def _on_toggle_status(self, user_id: int) -> None:
        success, msg = UserService.toggle_user_status(user_id)
        if success:
            QMessageBox.information(self, "Status Updated", msg)
            self.load_users()
        else:
            QMessageBox.warning(self, "Error", msg)

    def _open_reset_password_dialog(self, user_id: int, username: str) -> None:
        dlg = ResetPasswordDialog(user_id, username, parent=self)
        if dlg.exec() == QDialog.Accepted:
            self.load_users()
