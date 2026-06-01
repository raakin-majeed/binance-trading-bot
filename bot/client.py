"""Binance Spot testnet client factory."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Final

from binance.client import Client
from dotenv import load_dotenv

from bot.logging_config import PROJECT_ROOT, get_logger

logger = get_logger(__name__)

SPOT_TESTNET_API_URL: Final[str] = "https://testnet.binance.vision/api"
API_KEY_ENV: Final[str] = "BINANCE_API_KEY"
API_SECRET_ENV: Final[str] = "BINANCE_API_SECRET"
ENV_FILE = PROJECT_ROOT / ".env"


class ConfigurationError(Exception):
    """Raised when required configuration is missing or invalid."""


def _load_env() -> None:
    """Load environment variables from the project ``.env`` file if present."""
    load_dotenv(ENV_FILE, override=False)


def _get_required_env(name: str) -> str:
    """
    Read a required environment variable.

    Raises:
        ConfigurationError: If the variable is unset or empty.
    """
    value = os.getenv(name, "").strip()
    if not value:
        raise ConfigurationError(
            f"Missing required environment variable: {name}. "
            f"Set it in .env or your environment."
        )
    return value


def clear_client_cache() -> None:
    """Clear the cached client (useful for tests or credential rotation)."""
    get_client.cache_clear()


@lru_cache(maxsize=1)
def get_client() -> Client:
    """
    Create and return a cached Binance Spot testnet client.

    API credentials are loaded from ``.env`` via ``python-dotenv``.

    Returns:
        Configured :class:`Client` instance pointed at Spot testnet.

    Raises:
        ConfigurationError: If API key or secret is not configured.
    """
    _load_env()

    api_key = _get_required_env(API_KEY_ENV)
    api_secret = _get_required_env(API_SECRET_ENV)

    client = Client(api_key, api_secret)
    client.API_URL = SPOT_TESTNET_API_URL

    logger.info("Binance Spot testnet client initialized (API_URL=%s)", client.API_URL)
    return client
