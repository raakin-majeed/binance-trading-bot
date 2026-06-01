"""Command-line interface for the Binance Futures Testnet trading bot."""

from __future__ import annotations

from decimal import Decimal
from typing import Any, Optional

import typer

from bot.client import ConfigurationError, get_client
from bot.logging_config import setup_logging
from bot.orders import NetworkError, OrderError, place_order
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

app = typer.Typer(
    name="trading-bot",
    help="Binance Futures Testnet trading bot.",
    add_completion=False,
    no_args_is_help=True,
)


@app.callback()
def main() -> None:
    """Binance Futures Testnet trading bot CLI."""


def _fail(message: str) -> None:
    """Print a failure message and exit with code 1."""
    typer.secho(f"Error: {message}", fg=typer.colors.RED, err=True)
    raise typer.Exit(code=1)


def _success(message: str) -> None:
    """Print a success message in green."""
    typer.secho(message, fg=typer.colors.GREEN)


def _display_value(value: Any) -> str:
    """Format a response field for CLI output."""
    if value is None or value == "":
        return "N/A"
    return str(value)


def _print_order_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: Decimal,
    price: Decimal | None,
) -> None:
    """Print a human-readable order summary before submission."""
    typer.echo("\n--- Order Summary ---")
    typer.echo(f"  Symbol:   {symbol}")
    typer.echo(f"  Side:     {side}")
    typer.echo(f"  Type:     {order_type}")
    typer.echo(f"  Quantity: {quantity}")
    if order_type == "LIMIT" and price is not None:
        typer.echo(f"  Price:    {price}")
    typer.echo("---------------------\n")


def _print_order_response(result: dict[str, Any]) -> None:
    """Print formatted order result fields."""
    typer.echo("\n--- Order Result ---")
    typer.echo(f"  Order ID:           {_display_value(result.get('order_id'))}")
    typer.echo(f"  Status:             {_display_value(result.get('status'))}")
    typer.echo(f"  Executed Quantity:  {_display_value(result.get('executed_qty'))}")
    typer.echo(f"  Average Price:      {_display_value(result.get('avg_price'))}")
    typer.echo("--------------------\n")


@app.command("order", help="Place a market or limit order.")
def order_command(
    symbol: str = typer.Option(..., "--symbol", help="Trading pair (e.g. BTCUSDT)."),
    side: str = typer.Option(..., "--side", help="Order side: BUY or SELL."),
    order_type: str = typer.Option(
        ...,
        "--type",
        help="Order type: MARKET or LIMIT.",
    ),
    quantity: str = typer.Option(..., "--quantity", help="Order quantity."),
    price: Optional[str] = typer.Option(
        None,
        "--price",
        help="Limit price (required for LIMIT orders).",
    ),
) -> None:
    """
    Place a market or limit order on Binance Futures testnet.

    Validates input, shows a summary, submits the order, and prints the result.
    """
    setup_logging()

    try:
        validated_symbol = validate_symbol(symbol)
        validated_side = validate_side(side)
        validated_type = validate_order_type(order_type)
        validated_quantity = validate_quantity(quantity)
        validated_price = validate_price(price, order_type=validated_type)
    except ValidationError as exc:
        _fail(str(exc))

    _print_order_summary(
        validated_symbol,
        validated_side,
        validated_type,
        validated_quantity,
        validated_price,
    )

    try:
        client = get_client()
        result = place_order(
            validated_symbol,
            validated_side,
            validated_type,
            validated_quantity,
            validated_price,
            client=client,
        )
    except ConfigurationError as exc:
        _fail(str(exc))
    except NetworkError as exc:
        _fail(str(exc))
    except OrderError as exc:
        _fail(str(exc))
    except ValidationError as exc:
        _fail(str(exc))

    _print_order_response(result)
    _success("Order placed successfully.")


if __name__ == "__main__":
    app()
