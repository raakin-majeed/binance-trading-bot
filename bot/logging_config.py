"""Logging configuration for the trading bot."""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOGGER_NAME = "trading_bot"
LOG_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIR / "trading_bot.log"
MAX_BYTES = 5 * 1024 * 1024  # 5 MB
BACKUP_COUNT = 3

_configured = False


def _ensure_log_directory() -> None:
    """Create the logs directory if it does not exist."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)


def setup_logging() -> logging.Logger:
    """
    Configure the trading_bot logger with rotating file and console handlers.

    File handler: DEBUG level, rotating at 5 MB with 3 backups.
    Console handler: WARNING level.

    Returns:
        The configured root logger instance for this application.
    """
    global _configured

    logger = logging.getLogger(LOGGER_NAME)

    if _configured:
        return logger

    _ensure_log_directory()
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    logger.handlers.clear()

    file_formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    console_formatter = logging.Formatter("%(levelname)s: %(message)s")

    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=MAX_BYTES,
        backupCount=BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(file_formatter)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.WARNING)
    console_handler.setFormatter(console_formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    for noisy_logger in ("urllib3", "binance", "requests"):
        logging.getLogger(noisy_logger).setLevel(logging.WARNING)

    _configured = True
    return logger


def get_logger(name: str | None = None) -> logging.Logger:
    """
    Return a configured logger for the trading bot.

    Args:
        name: Optional child logger name. Uses the root trading_bot logger if omitted.

    Returns:
        A configured :class:`logging.Logger` instance.
    """
    setup_logging()
    if name is None:
        return logging.getLogger(LOGGER_NAME)
    return logging.getLogger(f"{LOGGER_NAME}.{name}")
