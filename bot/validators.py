"""Input validation for trading operations."""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from typing import Final

VALID_SIDES: Final[frozenset[str]] = frozenset({"BUY", "SELL"})
VALID_ORDER_TYPES: Final[frozenset[str]] = frozenset({"MARKET", "LIMIT"})
_SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{2,32}$")


class ValidationError(ValueError):
    """Raised when trading input fails validation."""


def _parse_positive_decimal(value: float | str | Decimal, field_name: str) -> Decimal:
    """Parse and validate a strictly positive, finite decimal."""
    try:
        parsed = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValidationError(f"Invalid {field_name} '{value}': must be numeric") from exc

    if not parsed.is_finite():
        raise ValidationError(f"{field_name.capitalize()} must be a finite number, got {value}")
    if parsed <= 0:
        raise ValidationError(f"{field_name.capitalize()} must be positive, got {value}")
    return parsed


def validate_symbol(symbol: str) -> str:
    """
    Validate and normalize a futures trading symbol.

    Args:
        symbol: Trading pair symbol (e.g. ``BTCUSDT``).

    Returns:
        Uppercase, stripped symbol string.

    Raises:
        ValidationError: If the symbol is empty or malformed.
    """
    if not isinstance(symbol, str):
        raise ValidationError(f"Symbol must be a string, got {type(symbol).__name__}")

    normalized = symbol.strip().upper()
    if not normalized:
        raise ValidationError("Symbol cannot be empty")
    if not _SYMBOL_PATTERN.match(normalized):
        raise ValidationError(
            f"Invalid symbol '{symbol}': expected 2-32 uppercase alphanumeric characters"
        )
    return normalized


def validate_side(side: str) -> str:
    """
    Validate order side.

    Args:
        side: Order side (``BUY`` or ``SELL``).

    Returns:
        Uppercase side string.

    Raises:
        ValidationError: If side is not BUY or SELL.
    """
    if not isinstance(side, str):
        raise ValidationError(f"Side must be a string, got {type(side).__name__}")

    normalized = side.strip().upper()
    if normalized not in VALID_SIDES:
        raise ValidationError(f"Invalid side '{side}': must be BUY or SELL")
    return normalized


def validate_order_type(order_type: str) -> str:
    """
    Validate order type.

    Args:
        order_type: Order type (``MARKET`` or ``LIMIT``).

    Returns:
        Uppercase order type string.

    Raises:
        ValidationError: If order type is not MARKET or LIMIT.
    """
    if not isinstance(order_type, str):
        raise ValidationError(
            f"Order type must be a string, got {type(order_type).__name__}"
        )

    normalized = order_type.strip().upper()
    if normalized not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}': must be MARKET or LIMIT"
        )
    return normalized


def validate_quantity(quantity: float | str | Decimal) -> Decimal:
    """
    Validate order quantity is a positive number.

    Args:
        quantity: Order quantity.

    Returns:
        Quantity as a :class:`Decimal`.

    Raises:
        ValidationError: If quantity is missing, non-numeric, or not positive.
    """
    return _parse_positive_decimal(quantity, "quantity")


def validate_price(
    price: float | str | Decimal | None,
    *,
    order_type: str,
) -> Decimal | None:
    """
    Validate order price based on order type.

    LIMIT orders require a positive price. MARKET orders must not include a price.

    Args:
        price: Order price, or None for market orders.
        order_type: Order type (``MARKET`` or ``LIMIT``).

    Returns:
        Price as :class:`Decimal` for LIMIT orders, or ``None`` for MARKET.

    Raises:
        ValidationError: If price rules for the order type are violated.
    """
    normalized_type = validate_order_type(order_type)

    if normalized_type == "MARKET":
        if price is not None:
            raise ValidationError("Price must not be set for MARKET orders")
        return None

    if price is None:
        raise ValidationError("Price is required for LIMIT orders")

    return _parse_positive_decimal(price, "price")
