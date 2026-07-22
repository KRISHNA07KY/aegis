"""AEGIS Sentinel - Theme & Styling System

Provides the custom Dark SOC Cyber Command Theme stylesheet (QSS), color palette tokens,
and dynamic style generators for PySide6 widgets.
"""

from typing import Dict


class ThemeColors:
    """Color palette tokens inspired by modern SOC & Law Enforcement Command Centers."""

    BG_DARK = "#0F172A"          # Deep Slate Canvas Background
    BG_SURFACE = "#1E293B"       # Card / Panel Background
    BG_SURFACE_HOVER = "#334155" # Elevated Hover Surface
    BG_SIDEBAR = "#090D16"       # Dark Navigation Sidebar

    BORDER_SUBTLE = "#1E293B"    # Very subtle border
    BORDER_DEFAULT = "#334155"   # Standard border
    BORDER_ACCENT = "#0284C7"    # Cyan active border

    ACCENT_CYAN = "#06B6D4"      # Primary Command Accent
    ACCENT_BLUE = "#3B82F6"      # Secondary Action Accent
    ACCENT_EMERALD = "#10B981"   # Active / Operational Status
    ACCENT_AMBER = "#F59E0B"     # Warning / Medium Threat
    ACCENT_RED = "#EF4444"       # Critical Alert / High Threat
    ACCENT_PURPLE = "#8B5CF6"    # AI / Analytics Accent

    TEXT_PRIMARY = "#F8FAFC"     # High Contrast White/Slate
    TEXT_SECONDARY = "#94A3B8"   # Subtle Slate Grey
    TEXT_MUTED = "#64748B"       # Disabled / Muted Text
    TEXT_CYAN = "#38BDF8"        # Highlighted Text Cyan


class ThemeStyle:
    """Global PySide6 Qt Stylesheet (QSS) loader."""

    @staticmethod
    def get_stylesheet() -> str:
        return f"""
        /* Global Reset & Base Application Style */
        QWidget {{
            background-color: {ThemeColors.BG_DARK};
            color: {ThemeColors.TEXT_PRIMARY};
            font-family: 'Segoe UI', 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            font-size: 13px;
            selection-background-color: {ThemeColors.ACCENT_CYAN};
            selection-color: {ThemeColors.BG_DARK};
        }}

        /* Main Window */
        QMainWindow {{
            background-color: {ThemeColors.BG_DARK};
        }}

        /* Scrollbars */
        QScrollBar:vertical {{
            border: none;
            background: {ThemeColors.BG_DARK};
            width: 8px;
            margin: 0px;
            border-radius: 4px;
        }}
        QScrollBar::handle:vertical {{
            background: {ThemeColors.BORDER_DEFAULT};
            min-height: 20px;
            border-radius: 4px;
        }}
        QScrollBar::handle:vertical:hover {{
            background: {ThemeColors.ACCENT_CYAN};
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}

        QScrollBar:horizontal {{
            border: none;
            background: {ThemeColors.BG_DARK};
            height: 8px;
            margin: 0px;
            border-radius: 4px;
        }}
        QScrollBar::handle:horizontal {{
            background: {ThemeColors.BORDER_DEFAULT};
            min-width: 20px;
            border-radius: 4px;
        }}
        QScrollBar::handle:horizontal:hover {{
            background: {ThemeColors.ACCENT_CYAN};
        }}
        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
            width: 0px;
        }}

        /* Buttons */
        QPushButton {{
            background-color: {ThemeColors.BG_SURFACE};
            color: {ThemeColors.TEXT_PRIMARY};
            border: 1px solid {ThemeColors.BORDER_DEFAULT};
            border-radius: 6px;
            padding: 8px 16px;
            font-weight: 600;
        }}
        QPushButton:hover {{
            background-color: {ThemeColors.BG_SURFACE_HOVER};
            border-color: {ThemeColors.ACCENT_CYAN};
            color: {ThemeColors.TEXT_CYAN};
        }}
        QPushButton:pressed {{
            background-color: {ThemeColors.ACCENT_CYAN};
            color: {ThemeColors.BG_DARK};
        }}
        QPushButton:disabled {{
            background-color: {ThemeColors.BG_DARK};
            border-color: {ThemeColors.BORDER_SUBTLE};
            color: {ThemeColors.TEXT_MUTED};
        }}

        /* Primary Accent Button */
        QPushButton[primary="true"] {{
            background-color: {ThemeColors.ACCENT_CYAN};
            color: {ThemeColors.BG_DARK};
            border: 1px solid {ThemeColors.ACCENT_CYAN};
            font-weight: 700;
        }}
        QPushButton[primary="true"]:hover {{
            background-color: {ThemeColors.TEXT_CYAN};
            border-color: {ThemeColors.TEXT_CYAN};
            color: {ThemeColors.BG_DARK};
        }}

        /* Line Edits & Text Fields */
        QLineEdit, QTextEdit, QPlainTextEdit {{
            background-color: {ThemeColors.BG_SURFACE};
            color: {ThemeColors.TEXT_PRIMARY};
            border: 1px solid {ThemeColors.BORDER_DEFAULT};
            border-radius: 6px;
            padding: 6px 10px;
        }}
        QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
            border: 1px solid {ThemeColors.ACCENT_CYAN};
        }}

        /* Labels */
        QLabel {{
            background-color: transparent;
            color: {ThemeColors.TEXT_PRIMARY};
        }}

        /* Frames and Cards */
        QFrame[card="true"] {{
            background-color: {ThemeColors.BG_SURFACE};
            border: 1px solid {ThemeColors.BORDER_DEFAULT};
            border-radius: 10px;
        }}

        /* Tooltips */
        QToolTip {{
            background-color: {ThemeColors.BG_SURFACE_HOVER};
            color: {ThemeColors.TEXT_PRIMARY};
            border: 1px solid {ThemeColors.ACCENT_CYAN};
            border-radius: 4px;
            padding: 4px 8px;
        }}

        /* Status Bar */
        QStatusBar {{
            background-color: {ThemeColors.BG_SIDEBAR};
            color: {ThemeColors.TEXT_SECONDARY};
            border-top: 1px solid {ThemeColors.BORDER_DEFAULT};
        }}

        /* Toolbar */
        QToolBar {{
            background-color: {ThemeColors.BG_SIDEBAR};
            border-bottom: 1px solid {ThemeColors.BORDER_DEFAULT};
            spacing: 8px;
            padding: 4px;
        }}

        /* Tab Widget */
        QTabWidget::pane {{
            border: 1px solid {ThemeColors.BORDER_DEFAULT};
            background-color: {ThemeColors.BG_SURFACE};
            border-radius: 6px;
        }}
        QTabBar::tab {{
            background-color: {ThemeColors.BG_DARK};
            color: {ThemeColors.TEXT_SECONDARY};
            padding: 8px 16px;
            border-top-left-radius: 6px;
            border-top-right-radius: 6px;
            margin-right: 2px;
        }}
        QTabBar::tab:selected {{
            background-color: {ThemeColors.BG_SURFACE};
            color: {ThemeColors.ACCENT_CYAN};
            font-weight: 700;
            border-bottom: 2px solid {ThemeColors.ACCENT_CYAN};
        }}
        QTabBar::tab:hover:!selected {{
            background-color: {ThemeColors.BG_SURFACE_HOVER};
            color: {ThemeColors.TEXT_PRIMARY};
        }}

        /* ProgressBar */
        QProgressBar {{
            border: 1px solid {ThemeColors.BORDER_DEFAULT};
            border-radius: 6px;
            background-color: {ThemeColors.BG_SURFACE};
            text-align: center;
            color: {ThemeColors.TEXT_PRIMARY};
        }}
        QProgressBar::chunk {{
            background-color: {ThemeColors.ACCENT_CYAN};
            border-radius: 5px;
        }}
        """
