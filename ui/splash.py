"""AEGIS Sentinel - Application Splash Screen

Dark SOC bootstrapper splash screen displaying system initialization status,
logo, title, subtitle, and live progress updates during startup.
"""

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QScreen
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QVBoxLayout,
    QWidget,
)

from config.constants import APP_NAME, APP_SUBTITLE, APP_VERSION
from config.theme import ThemeColors


class SplashWindow(QWidget):
    """Custom PySide6 Frameless Dark Theme Splash Screen Widget."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.SplashScreen)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setFixedSize(620, 360)

        # Main Frame
        frame = QFrame(self)
        frame.setGeometry(0, 0, 620, 360)
        frame.setStyleSheet(
            f"""
            QFrame {{
                background-color: {ThemeColors.BG_DARK};
                border: 2px solid {ThemeColors.ACCENT_CYAN};
                border-radius: 12px;
            }}
            """
        )

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(36, 36, 36, 28)

        # Shield Icon & Header Text
        header_box = QHBoxLayout()

        shield_lbl = QLabel("🛡️")
        shield_lbl.setStyleSheet("font-size: 42px; border: none; background: transparent;")

        titles_vbox = QVBoxLayout()
        titles_vbox.setSpacing(2)

        title_lbl = QLabel(APP_NAME.upper())
        title_lbl.setStyleSheet(
            f"font-size: 26px; font-weight: 900; letter-spacing: 2px; color: {ThemeColors.TEXT_PRIMARY}; border: none; background: transparent;"
        )

        subtitle_lbl = QLabel(APP_SUBTITLE)
        subtitle_lbl.setStyleSheet(
            f"font-size: 11px; font-weight: 600; color: {ThemeColors.ACCENT_CYAN}; border: none; background: transparent;"
        )
        subtitle_lbl.setWordWrap(True)

        titles_vbox.addWidget(title_lbl)
        titles_vbox.addWidget(subtitle_lbl)

        header_box.addWidget(shield_lbl)
        header_box.addSpacing(12)
        header_box.addLayout(titles_vbox, stretch=1)

        layout.addLayout(header_box)
        layout.addStretch()

        # Status Message Label
        self.status_label = QLabel("Initializing AEGIS Command Subsystems...")
        self.status_label.setStyleSheet(
            f"font-size: 12px; font-weight: 600; color: {ThemeColors.TEXT_SECONDARY}; border: none; background: transparent;"
        )
        layout.addWidget(self.status_label)

        # Progress Bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(10)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setStyleSheet(
            f"""
            QProgressBar {{
                background-color: {ThemeColors.BG_SURFACE};
                border: 1px solid {ThemeColors.BORDER_DEFAULT};
                border-radius: 4px;
            }}
            QProgressBar::chunk {{
                background-color: {ThemeColors.ACCENT_CYAN};
                border-radius: 3px;
            }}
            """
        )
        layout.addWidget(self.progress_bar)

        # Footer Version Info
        version_lbl = QLabel(f"Platform Architecture Release v{APP_VERSION} | Public Safety Intelligence")
        version_lbl.setStyleSheet(
            f"font-size: 10px; color: {ThemeColors.TEXT_MUTED}; border: none; background: transparent; margin-top: 6px;"
        )
        layout.addWidget(version_lbl, alignment=Qt.AlignRight)

        self._center_on_screen()

    def _center_on_screen(self) -> None:
        """Center splash window on the primary screen."""
        screen = QApplication.primaryScreen()
        if screen:
            geo = screen.availableGeometry()
            x = (geo.width() - self.width()) // 2
            y = (geo.height() - self.height()) // 2
            self.move(geo.x() + x, geo.y() + y)

    def set_progress(self, percent: int, message: str) -> None:
        """Update progress bar percentage and status message text."""
        self.progress_bar.setValue(percent)
        self.status_label.setText(message)
        QApplication.processEvents()
