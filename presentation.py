"""User-facing messages and formatting (no business logic)."""

from __future__ import annotations

from typing import Any

from bot.client import ConfigurationError
from bot.orders import NetworkError, OrderError
from bot.validators import ValidationError


def friendly_validation_message(error: ValidationError) -> str:
    """Convert backend validation errors into user-friendly text."""
    message = str(error).strip()

    if "must be MARKET or LIMIT" in message:
        return "Invalid order type.\nPlease choose MARKET or LIMIT."

    if "must be BUY or SELL" in message:
        return "Invalid order side.\nPlease choose BUY or SELL."

    if message == "Symbol cannot be empty":
        return "Symbol is required.\nPlease enter a trading pair (e.g. BTCUSDT)."

    if "Invalid symbol" in message and "alphanumeric" in message:
        return (
            "Invalid symbol format.\n"
            "Use 2–32 uppercase letters and numbers (e.g. BTCUSDT)."
        )

    if "Price must not be set for MARKET orders" in message:
        return "Price is not used for MARKET orders.\nLeave the price empty."

    if message == "Price is required for LIMIT orders":
        return "Price is required for LIMIT orders.\nPlease enter a limit price."

    if message.startswith("Invalid quantity"):
        return "Invalid quantity.\nPlease enter a positive number."

    if message.startswith("Quantity must be"):
        return "Quantity must be a positive number greater than zero."

    if message.startswith("Invalid price"):
        return "Invalid price.\nPlease enter a positive number."

    if message.startswith("Price must be"):
        return "Price must be a positive number greater than zero."

    return message


def friendly_configuration_message(error: ConfigurationError) -> str:
    """Format configuration errors for end users."""
    return (
        f"{error}\n\n"
        "Copy `.env.example` to `.env` and set your Spot Testnet API credentials."
    )


def friendly_order_message(error: OrderError) -> str:
    """Format order errors for end users."""
    return f"Order failed: {error}"


def friendly_network_message(error: NetworkError) -> str:
    """Format network errors for end users."""
    return f"Network error: {error}\nCheck your connection and try again."


def display_value(value: Any) -> str:
    """Format a response field for display."""
    if value is None or value == "":
        return "N/A"
    return str(value)
