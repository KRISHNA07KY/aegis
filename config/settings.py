"""AEGIS Sentinel - Settings Configuration

Centralized management of application parameters, filesystem paths, database configuration,
UI properties, and runtime environment settings.
"""

from dataclasses import dataclass, field
from pathlib import Path
import sys
from typing import Dict, Any


def _get_root_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent.parent


@dataclass
class AppPaths:
    """Central manager for application directory paths."""

    root_dir: Path = field(default_factory=_get_root_dir)

    @property
    def config_dir(self) -> Path:
        return self.root_dir / "config"

    @property
    def database_dir(self) -> Path:
        path = self.root_dir / "database"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def logs_dir(self) -> Path:
        path = self.root_dir / "logs"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def db_file(self) -> Path:
        return self.database_dir / "aegis_sentinel.db"

    @property
    def assets_dir(self) -> Path:
        return self.root_dir / "assets"

    @property
    def icons_dir(self) -> Path:
        path = self.assets_dir / "icons"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def logos_dir(self) -> Path:
        path = self.assets_dir / "logos"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def images_dir(self) -> Path:
        path = self.assets_dir / "images"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def uploads_dir(self) -> Path:
        path = self.root_dir / "uploads"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def sample_data_dir(self) -> Path:
        path = self.root_dir / "sample_data"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def docs_dir(self) -> Path:
        path = self.root_dir / "docs"
        path.mkdir(parents=True, exist_ok=True)
        return path


@dataclass
class WindowSettings:
    """Window geometry and display preferences."""

    default_width: int = 1400
    default_height: int = 900
    min_width: int = 1100
    min_height: int = 700
    title: str = "AEGIS Sentinel - Public Safety Command Platform"
    splash_duration_ms: int = 2000


@dataclass
class DatabaseSettings:
    """Database connection and lifecycle options."""

    db_path: Path = field(default_factory=lambda: AppPaths().db_file)
    timeout_seconds: float = 10.0
    auto_migration: bool = True


@dataclass
class SecuritySettings:
    """Security credentials and encryption placeholders."""

    groq_api_key: str = ""
    jwt_secret_placeholder: str = "AEGIS-SECURE-KEY-PLACEHOLDER-2026"
    session_timeout_minutes: int = 60


class Settings:
    """Global configuration singleton manager."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Settings, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self) -> None:
        self.paths = AppPaths()
        self.window = WindowSettings()
        self.database = DatabaseSettings(db_path=self.paths.db_file)
        self.security = SecuritySettings()
        self.debug: bool = True
        self.log_level: str = "INFO"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "root_dir": str(self.paths.root_dir),
            "db_file": str(self.paths.db_file),
            "logs_dir": str(self.paths.logs_dir),
            "window_size": f"{self.window.default_width}x{self.window.default_height}",
            "debug": self.debug,
            "log_level": self.log_level,
        }


# Global settings accessor instance
settings = Settings()
