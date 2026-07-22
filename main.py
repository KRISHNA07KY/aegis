"""AEGIS Sentinel - Main Application Entrypoint

Initializes system loggers, database engine, dark SOC theme, splash screen,
and launches the PySide6 Authentication flow and Command Platform.

Application Architecture:
    - Pure Native Python 3.12+ / PySide6 Desktop Stack
    - Object-Oriented Architecture & Clean SOLID Principles
    - SQLite Engine with System Tables, Versioned Migrations & User RBAC
    - SOC Cyber Command Visual Interface Design System
"""

from pathlib import Path
import sys
from typing import Optional

# Ensure root directory is in sys.path
root_dir = Path(__file__).resolve().parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QApplication, QMessageBox

from config.logger import AppLogger, get_logger
from config.settings import settings
from config.theme import ThemeStyle
from database.migrations import MigrationRunner
from database.schema import SchemaInitializer
from ui.login_window import LoginWindow
from ui.main_window import MainWindow
from ui.splash import SplashWindow


def global_exception_dialog(exc_type, exc_value, exc_traceback):
    """Global exception handler displaying a friendly error dialog to the user."""
    logger = get_logger()
    AppLogger.handle_uncaught_exception(exc_type, exc_value, exc_traceback)

    error_msg = f"An unhandled error occurred in AEGIS Sentinel:\n\n{exc_value}"
    if QApplication.instance():
        msg_box = QMessageBox()
        msg_box.setIcon(QMessageBox.Critical)
        msg_box.setWindowTitle("AEGIS Sentinel - System Error")
        msg_box.setText("Application Execution Exception")
        msg_box.setInformativeText(error_msg)
        msg_box.setStandardButtons(QMessageBox.Ok)
        msg_box.exec()


class AppController:
    """Master Application Lifecycle Controller managing login and main window windows."""

    def __init__(self, app: QApplication):
        self.app = app
        self.logger = get_logger()
        self.splash: Optional[SplashWindow] = None
        self.login_win: Optional[LoginWindow] = None
        self.main_win: Optional[MainWindow] = None

    def start(self) -> None:
        """Display splash screen and initialize database subsystems."""
        self.splash = SplashWindow()
        self.splash.show()
        self.app.processEvents()

        # Step 1: Schema Initialization
        self.splash.set_progress(30, "Initializing SQLite Database Engine...")
        self.app.processEvents()
        SchemaInitializer.initialize_schema()

        # Step 2: Run Database Migrations (v0.1.0, v0.2.0 & v0.3.0)
        self.splash.set_progress(60, "Verifying Schema Version & RBAC Migrations...")
        self.app.processEvents()
        MigrationRunner.run_migrations()

        # Step 3: Transition to Login Window
        self.splash.set_progress(90, "Loading Authentication Subsystem...")
        self.app.processEvents()

        def launch_login():
            if self.splash:
                self.splash.close()
                self.splash = None
            self.show_login()

        QTimer.singleShot(settings.window.splash_duration_ms, launch_login)

    def show_login(self) -> None:
        """Display Login Window."""
        if self.main_win:
            self.main_win.close()
            self.main_win = None

        self.login_win = LoginWindow()
        self.login_win.login_success.connect(self.on_login_success)
        self.login_win.show()
        self.logger.info("LoginWindow active and waiting for authentication.")

    def on_login_success(self, user_dict: dict) -> None:
        """Handle successful authentication from Login Window."""
        self.logger.info(f"Login success signal received for '{user_dict['username']}'. Opening MainWindow.")
        self.main_win = MainWindow()
        self.main_win.load_user_session(user_dict)
        self.main_win.logout_requested.connect(self.show_login)
        self.main_win.show()


def bootstrap_application() -> int:
    """Bootstrap application subsystems and launch AppController."""
    sys.excepthook = global_exception_dialog

    logger = AppLogger.setup_logging()
    logger.info("Starting AEGIS Sentinel Application Bootstrap...")

    app = QApplication(sys.argv)
    app.setApplicationName(settings.window.title)
    app.setOrganizationName("Public Safety Command")
    app.setStyleSheet(ThemeStyle.get_stylesheet())

    controller = AppController(app)
    controller.start()

    exit_code = app.exec()
    AppLogger.log_shutdown()
    return exit_code


if __name__ == "__main__":
    sys.exit(bootstrap_application())
