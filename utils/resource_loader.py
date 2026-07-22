"""AEGIS Sentinel - Resource Loader Utility

Provides safe resource path resolution, asset loading (icons, logos), font verification,
and configuration bootstrapping.
"""

from pathlib import Path
from typing import Optional
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QApplication

from config.logger import get_logger
from config.settings import settings

logger = get_logger()


class ResourceLoader:
    """Safe asset resolution and UI resource provider."""

    @staticmethod
    def get_asset_path(category: str, filename: str) -> Path:
        """Resolve full path to an asset file in assets/<category>/."""
        if category == "icons":
            return settings.paths.icons_dir / filename
        elif category == "logos":
            return settings.paths.logos_dir / filename
        elif category == "images":
            return settings.paths.images_dir / filename
        return settings.paths.assets_dir / category / filename

    @classmethod
    def load_icon(cls, icon_name: str) -> QIcon:
        """Load QIcon from file system or fallback to standard system icon."""
        icon_path = cls.get_asset_path("icons", f"{icon_name}.png")
        if icon_path.exists():
            return QIcon(str(icon_path))
        
        # Fallback to standard Qt theme icon if specific PNG is absent
        fallback_map = {
            "dashboard": QIcon.fromTheme("dashboard"),
            "investigation": QIcon.fromTheme("system-search"),
            "complaint": QIcon.fromTheme("document-edit"),
            "network": QIcon.fromTheme("network-workgroup"),
            "mule": QIcon.fromTheme("finance"),
            "vision": QIcon.fromTheme("image-x-generic"),
            "map": QIcon.fromTheme("mark-location"),
            "report": QIcon.fromTheme("document-print"),
            "audit": QIcon.fromTheme("utilities-system-monitor"),
            "settings": QIcon.fromTheme("preferences-system"),
        }
        return fallback_map.get(icon_name, QIcon())

    @classmethod
    def load_pixmap(cls, category: str, filename: str, width: int = 0, height: int = 0) -> QPixmap:
        """Load QPixmap with optional scaling."""
        path = cls.get_asset_path(category, filename)
        if path.exists():
            pixmap = QPixmap(str(path))
            if width > 0 and height > 0:
                return pixmap.scaled(width, height)
            return pixmap
        return QPixmap()
