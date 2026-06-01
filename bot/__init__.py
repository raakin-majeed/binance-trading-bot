"""
Binance Spot Testnet trading bot backend package.

Provides client initialization, validation, order placement, and logging utilities.
"""

from bot.client import ConfigurationError, clear_client_cache, get_client
from bot.logging_config import get_logger, setup_logging
from bot.orders import (
    NetworkError,
    OrderError,
    place_limit_order,
    place_market_order,
    place_order,
)
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

__all__ = [
    "ConfigurationError",
    "NetworkError",
    "OrderError",
    "ValidationError",
    "clear_client_cache",
    "get_client",
    "get_logger",
    "place_limit_order",
    "place_market_order",
    "place_order",
    "setup_logging",
    "validate_order_type",
    "validate_price",
    "validate_quantity",
    "validate_side",
    "validate_symbol",
]

__version__ = "0.1.0"
