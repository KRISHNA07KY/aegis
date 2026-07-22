"""AEGIS Sentinel - Enterprise Logging Infrastructure

Configures multi-handler logging with console formatting, file rotation, startup/shutdown
lifecycle auditing, and global uncaught exception trapping.
"""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
import sys
import traceback
from typing import Callable, Optional

from config.settings import settings


class AppLogger:
    """Enterprise Logging Manager for AEGIS Sentinel."""

    _initialized: bool = False
    _logger: Optional[logging.Logger] = None

    @classmethod
    def setup_logging(cls) -> logging.Logger:
        """Initialize console and file log handlers with rotation."""
        if cls._initialized and cls._logger:
            return cls._logger

        log_dir: Path = settings.paths.logs_dir
        log_file: Path = log_dir / "aegis_sentinel.log"

        logger = logging.getLogger("AEGIS")
        logger.setLevel(logging.DEBUG if settings.debug else logging.INFO)

        # Clear existing handlers if re-initialized
        if logger.hasHandlers():
            logger.handlers.clear()

        # Custom Formatters
        console_formatter = logging.Formatter(
            "[%(asctime)s] [%(levelname)-8s] [%(name)s] %(message)s",
            datefmt="%H:%M:%S"
        )
        file_formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(filename)s:%(lineno)d | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        # Console Handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.DEBUG if settings.debug else logging.INFO)
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)

        # Rotating File Handler (Max 10 MB, 5 Backups)
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=10 * 1024 * 1024,
            backupCount=5,
            encoding="utf-8"
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

        cls._logger = logger
        cls._initialized = True

        # Log system startup event
        logger.info(f"=== AEGIS Sentinel v{settings.window.title} Initializing ===")
        logger.info(f"Log Destination: {log_file}")
        logger.info(f"Database Target: {settings.database.db_path}")

        # Install global exception handler hook
        sys.excepthook = cls.handle_uncaught_exception

        return logger

    @classmethod
    def get_logger(cls) -> logging.Logger:
        """Retrieve active logger instance."""
        if not cls._initialized:
            return cls.setup_logging()
        return cls._logger or logging.getLogger("AEGIS")

    @classmethod
    def handle_uncaught_exception(
        cls,
        exc_type: type,
        exc_value: BaseException,
        exc_traceback: Optional[object]
    ) -> None:
        """Global exception handler callback logging unhandled exceptions."""
        logger = cls.get_logger()
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return

        tb_lines = traceback.format_exception(exc_type, exc_value, exc_traceback)
        tb_text = "".join(tb_lines)
        logger.critical(f"UNCAUGHT EXCEPTION TRIGGERED:\n{tb_text}")

    @classmethod
    def log_shutdown(cls) -> None:
        """Log explicit application shutdown sequence."""
        if cls._initialized:
            logger = cls.get_logger()
            logger.info("=== AEGIS Sentinel Normal Application Shutdown ===")


# Package-level convenience accessor
get_logger: Callable[[], logging.Logger] = AppLogger.get_logger
