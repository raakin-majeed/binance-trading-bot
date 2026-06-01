"""Order placement for Binance Spot testnet."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Any

from binance.client import Client
from binance.exceptions import (
    BinanceAPIException,
    BinanceOrderException,
    BinanceRequestException,
)
from requests.exceptions import ConnectionError as RequestsConnectionError
from requests.exceptions import RequestException, Timeout

from bot.client import get_client
from bot.logging_config import get_logger
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

logger = get_logger(__name__)

LIMIT_TIME_IN_FORCE = "GTC"
_ZERO_AVG_PRICE_VALUES = frozenset(
    {"", "0", "0.0", "0.00", "0.000", "0.0000", "0.00000", "0.000000", "0.00000000"}
)


class OrderError(Exception):
    """Raised when an order cannot be placed or processed."""


class NetworkError(OrderError):
    """Raised when a network-level failure occurs while placing an order."""


def _avg_price_from_fills(fills: list[dict[str, Any]]) -> str | None:
    """Calculate volume-weighted average price from Spot order fills."""
    total_qty = Decimal("0")
    total_quote = Decimal("0")

    for fill in fills:
        if not isinstance(fill, dict):
            continue
        try:
            qty = Decimal(str(fill.get("qty", "0")))
            price = Decimal(str(fill.get("price", "0")))
        except (InvalidOperation, TypeError, ValueError):
            continue
        if qty <= 0 or price <= 0:
            continue
        total_qty += qty
        total_quote += qty * price

    if total_qty <= 0:
        return None

    avg = total_quote / total_qty
    return _decimal_to_api(avg)


def _avg_price_from_cumulative(response: dict[str, Any]) -> str | None:
    """Derive average price from cumulative quote quantity and executed quantity."""
    executed_qty = response.get("executedQty")
    cumulative_quote = response.get("cummulativeQuoteQty")

    if executed_qty in (None, "") or cumulative_quote in (None, ""):
        return None

    try:
        executed = Decimal(str(executed_qty))
        cumulative = Decimal(str(cumulative_quote))
    except (InvalidOperation, TypeError, ValueError):
        return None

    if executed <= 0:
        return None

    return _decimal_to_api(cumulative / executed)


def _resolve_avg_price(response: dict[str, Any]) -> str:
    """
    Resolve average execution price from a Spot order response.

    Spot responses often omit ``avgPrice``. Falls back to fills, then cumulative
    quote fields, then ``"0"``.
    """
    avg_price = response.get("avgPrice")
    if avg_price is not None and str(avg_price) not in _ZERO_AVG_PRICE_VALUES:
        return str(avg_price)

    fills = response.get("fills")
    if isinstance(fills, list) and fills:
        from_fills = _avg_price_from_fills(fills)
        if from_fills is not None:
            return from_fills

    from_cumulative = _avg_price_from_cumulative(response)
    if from_cumulative is not None:
        return from_cumulative

    return "0"


def _normalize_order_response(response: dict[str, Any]) -> dict[str, Any]:
    """
    Normalize a Binance Spot order API response into a consistent dictionary.

    Args:
        response: Raw response from the Binance API.

    Returns:
        Normalized order payload with stable keys and the raw response attached.
    """
    executed_qty = response.get("executedQty")
    if executed_qty in (None, ""):
        executed_qty = None

    return {
        "order_id": response.get("orderId"),
        "client_order_id": response.get("clientOrderId"),
        "symbol": response.get("symbol"),
        "side": response.get("side"),
        "type": response.get("type"),
        "status": response.get("status"),
        "quantity": response.get("origQty"),
        "executed_qty": executed_qty,
        "price": response.get("price"),
        "avg_price": _resolve_avg_price(response),
        "time_in_force": response.get("timeInForce"),
        "update_time": response.get("transactTime") or response.get("updateTime"),
        "raw": response,
    }


def _decimal_to_api(value: Decimal) -> str:
    """Format a Decimal as a string suitable for the Binance API."""
    text = format(value, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text or "0"


def _place_order(client: Client, **params: Any) -> dict[str, Any]:
    """
    Send an order to Binance and return a normalized response.

    Args:
        client: Authenticated Spot client.
        **params: Order parameters for ``create_order``.

    Returns:
        Normalized order dictionary.

    Raises:
        OrderError: On API client or server errors.
        NetworkError: On connection or timeout failures.
    """
    logger.info("Order request: %s", params)

    try:
        raw_response = client.create_order(**params)
    except (RequestsConnectionError, Timeout) as exc:
        logger.exception("Network error while placing order")
        raise NetworkError(f"Network failure while placing order: {exc}") from exc
    except RequestException as exc:
        logger.exception("Request error while placing order")
        raise NetworkError(f"Request failed while placing order: {exc}") from exc
    except BinanceRequestException as exc:
        logger.error("Binance request error: %s", exc)
        raise NetworkError(f"Binance request error: {exc}") from exc
    except BinanceOrderException as exc:
        logger.error(
            "Binance order error: code=%s message=%s",
            exc.code,
            exc.message,
        )
        raise OrderError(f"Order rejected (code={exc.code}): {exc.message}") from exc
    except BinanceAPIException as exc:
        logger.error(
            "Binance API error: status=%s code=%s message=%s",
            exc.status_code,
            exc.code,
            exc.message,
        )
        raise OrderError(f"Order rejected (code={exc.code}): {exc.message}") from exc
    except Exception as exc:
        logger.exception("Unexpected error while placing order")
        raise OrderError(f"Unexpected error while placing order: {exc}") from exc

    if not isinstance(raw_response, dict):
        raise OrderError(f"Unexpected order response type: {type(raw_response).__name__}")

    logger.info("Order raw response: %s", raw_response)
    return _normalize_order_response(raw_response)


def place_market_order(
    symbol: str,
    side: str,
    quantity: float | str | Decimal,
    *,
    client: Client | None = None,
) -> dict[str, Any]:
    """
    Place a MARKET order on Binance Spot testnet.

    Args:
        symbol: Trading pair (e.g. ``BTCUSDT``).
        side: ``BUY`` or ``SELL``.
        quantity: Positive order quantity.
        client: Optional pre-built client; uses :func:`bot.client.get_client` if omitted.

    Returns:
        Normalized order response dictionary.

    Raises:
        ValidationError: If inputs fail validation.
        OrderError: If the exchange rejects the order.
        NetworkError: On connectivity failures.
    """
    validated_symbol = validate_symbol(symbol)
    validated_side = validate_side(side)
    validated_quantity = validate_quantity(quantity)
    validate_order_type("MARKET")
    validate_price(None, order_type="MARKET")

    spot_client = client or get_client()
    params: dict[str, Any] = {
        "symbol": validated_symbol,
        "side": validated_side,
        "type": "MARKET",
        "quantity": _decimal_to_api(validated_quantity),
    }

    return _place_order(spot_client, **params)


def place_limit_order(
    symbol: str,
    side: str,
    quantity: float | str | Decimal,
    price: float | str | Decimal,
    *,
    client: Client | None = None,
) -> dict[str, Any]:
    """
    Place a LIMIT order on Binance Spot testnet.

    Args:
        symbol: Trading pair (e.g. ``BTCUSDT``).
        side: ``BUY`` or ``SELL``.
        quantity: Positive order quantity.
        price: Positive limit price.
        client: Optional pre-built client; uses :func:`bot.client.get_client` if omitted.

    Returns:
        Normalized order response dictionary.

    Raises:
        ValidationError: If inputs fail validation.
        OrderError: If the exchange rejects the order.
        NetworkError: On connectivity failures.
    """
    validated_symbol = validate_symbol(symbol)
    validated_side = validate_side(side)
    validated_quantity = validate_quantity(quantity)
    validated_price = validate_price(price, order_type="LIMIT")

    if validated_price is None:
        raise ValidationError("Price is required for LIMIT orders")

    spot_client = client or get_client()
    params: dict[str, Any] = {
        "symbol": validated_symbol,
        "side": validated_side,
        "type": "LIMIT",
        "timeInForce": LIMIT_TIME_IN_FORCE,
        "quantity": _decimal_to_api(validated_quantity),
        "price": _decimal_to_api(validated_price),
    }

    return _place_order(spot_client, **params)


def place_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float | str | Decimal,
    price: float | str | Decimal | None = None,
    *,
    client: Client | None = None,
) -> dict[str, Any]:
    """
    Place a market or limit order after validating all inputs.

    Args:
        symbol: Trading pair (e.g. ``BTCUSDT``).
        side: ``BUY`` or ``SELL``.
        order_type: ``MARKET`` or ``LIMIT``.
        quantity: Positive order quantity.
        price: Limit price; required for ``LIMIT``, must be omitted for ``MARKET``.
        client: Optional pre-built client.

    Returns:
        Normalized order response dictionary.
    """
    validated_symbol = validate_symbol(symbol)
    validated_side = validate_side(side)
    validated_type = validate_order_type(order_type)
    validated_quantity = validate_quantity(quantity)
    validated_price = validate_price(price, order_type=validated_type)

    spot_client = client or get_client()

    if validated_type == "MARKET":
        params: dict[str, Any] = {
            "symbol": validated_symbol,
            "side": validated_side,
            "type": "MARKET",
            "quantity": _decimal_to_api(validated_quantity),
        }
        return _place_order(spot_client, **params)

    if validated_price is None:
        raise ValidationError("Price is required for LIMIT orders")

    params = {
        "symbol": validated_symbol,
        "side": validated_side,
        "type": "LIMIT",
        "timeInForce": LIMIT_TIME_IN_FORCE,
        "quantity": _decimal_to_api(validated_quantity),
        "price": _decimal_to_api(validated_price),
    }
    return _place_order(spot_client, **params)
