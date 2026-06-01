"""Command-line interface for the Binance Spot Testnet trading bot."""

from __future__ import annotations

from decimal import Decimal
from typing import Any, Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table
from rich.text import Text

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
from presentation import (
    display_value,
    friendly_configuration_message,
    friendly_network_message,
    friendly_order_message,
    friendly_validation_message,
)

console = Console()
INTERACTIVE_SYMBOLS = ("BTCUSDT", "ETHUSDT")

app = typer.Typer(
    name="trading-bot",
    help="Binance Spot Testnet trading bot.",
    add_completion=False,
    no_args_is_help=True,
)


@app.callback()
def main() -> None:
    """Binance Spot Testnet trading bot CLI."""


def _fail(message: str, *, use_rich: bool = True) -> None:
    """Print a failure message and exit with code 1."""
    if use_rich:
        console.print(Panel(message, title="Error", border_style="red"))
    else:
        typer.secho(f"Error: {message}", fg=typer.colors.RED, err=True)
    raise typer.Exit(code=1)


def _success(message: str) -> None:
    """Print a success message."""
    console.print(Panel(message, title="Success", border_style="green"))


def _print_order_summary_rich(
    symbol: str,
    side: str,
    order_type: str,
    quantity: Decimal,
    price: Decimal | None,
) -> None:
    """Render order summary in a Rich table."""
    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Field", style="bold cyan")
    table.add_column("Value", style="white")
    table.add_row("Symbol", symbol)
    table.add_row("Side", side)
    table.add_row("Type", order_type)
    table.add_row("Quantity", str(quantity))
    if order_type == "LIMIT" and price is not None:
        table.add_row("Price", str(price))
    console.print(Panel(table, title="Order Summary", border_style="blue"))


def _print_order_response_rich(result: dict[str, Any]) -> None:
    """Render order result in a Rich table."""
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Field", style="cyan")
    table.add_column("Value", style="white")
    table.add_row("Order ID", display_value(result.get("order_id")))
    table.add_row("Status", display_value(result.get("status")))
    table.add_row("Executed Quantity", display_value(result.get("executed_qty")))
    table.add_row("Average Price", display_value(result.get("avg_price")))
    console.print(Panel(table, title="Order Result", border_style="green"))


def _validate_order_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str],
) -> tuple[str, str, str, Decimal, Decimal | None]:
    """Run backend validators and return normalized values."""
    validated_symbol = validate_symbol(symbol)
    validated_side = validate_side(side)
    validated_type = validate_order_type(order_type)
    validated_quantity = validate_quantity(quantity)
    validated_price = validate_price(price, order_type=validated_type)
    return (
        validated_symbol,
        validated_side,
        validated_type,
        validated_quantity,
        validated_price,
    )


def _execute_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    *,
    show_summary: bool = True,
) -> None:
    """Validate, submit, and display order results using the backend."""
    setup_logging()

    try:
        validated = _validate_order_inputs(symbol, side, order_type, quantity, price)
    except ValidationError as exc:
        _fail(friendly_validation_message(exc))

    (
        validated_symbol,
        validated_side,
        validated_type,
        validated_quantity,
        validated_price,
    ) = validated

    if show_summary:
        _print_order_summary_rich(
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
        _fail(friendly_configuration_message(exc))
    except NetworkError as exc:
        _fail(friendly_network_message(exc))
    except OrderError as exc:
        _fail(friendly_order_message(exc))
    except ValidationError as exc:
        _fail(friendly_validation_message(exc))

    _print_order_response_rich(result)
    _success("Order placed successfully.")


def _prompt_menu_choice(prompt: str, options: dict[str, str]) -> str:
    """Prompt for a numbered menu and return the selected value."""
    console.print(f"\n[bold]{prompt}[/bold]")
    for key, label in options.items():
        console.print(f"  [cyan]{key}[/cyan]. {label}")

    valid_keys = set(options)
    while True:
        choice = Prompt.ask("Your choice", default=next(iter(options))).strip()
        if choice in valid_keys:
            return options[choice]
        console.print(
            Panel(
                f"Invalid choice '{choice}'.\nPlease enter one of: {', '.join(sorted(valid_keys))}.",
                title="Invalid input",
                border_style="yellow",
            )
        )


def _run_interactive_flow() -> None:
    """Guided interactive order placement."""
    console.print(
        Panel(
            Text("Binance Trading Bot", justify="center", style="bold white"),
            subtitle="Spot Testnet — Interactive Mode",
            border_style="bright_blue",
        )
    )

    symbol_table = Table(show_header=False, box=None)
    symbol_table.add_column(style="bold")
    for index, sym in enumerate(INTERACTIVE_SYMBOLS, start=1):
        symbol_table.add_row(f"[{index}] {sym}")
    console.print(Panel(symbol_table, title="Select Symbol", border_style="cyan"))

    while True:
        symbol_choice = Prompt.ask("Symbol number or name", default="1").strip()
        if symbol_choice.isdigit():
            index = int(symbol_choice) - 1
            if 0 <= index < len(INTERACTIVE_SYMBOLS):
                symbol = INTERACTIVE_SYMBOLS[index]
                break
            console.print(
                Panel(
                    f"Please enter a number between 1 and {len(INTERACTIVE_SYMBOLS)}.",
                    title="Invalid Symbol",
                    border_style="yellow",
                )
            )
            continue
        try:
            symbol = validate_symbol(symbol_choice)
            break
        except ValidationError as exc:
            console.print(
                Panel(
                    friendly_validation_message(exc),
                    title="Invalid Symbol",
                    border_style="yellow",
                )
            )

    side = _prompt_menu_choice("Select Side", {"1": "BUY", "2": "SELL"})
    order_type = _prompt_menu_choice(
        "Select Order Type",
        {"1": "MARKET", "2": "LIMIT"},
    )

    while True:
        quantity_input = Prompt.ask("Enter Quantity")
        try:
            validate_quantity(quantity_input)
            break
        except ValidationError as exc:
            console.print(
                Panel(
                    friendly_validation_message(exc),
                    title="Invalid Quantity",
                    border_style="yellow",
                )
            )

    price_input: Optional[str] = None
    if order_type == "LIMIT":
        while True:
            price_input = Prompt.ask("Enter Price")
            try:
                validate_price(price_input, order_type="LIMIT")
                break
            except ValidationError as exc:
                console.print(
                    Panel(
                        friendly_validation_message(exc),
                        title="Invalid Price",
                        border_style="yellow",
                    )
                )

    try:
        validated = _validate_order_inputs(
            symbol, side, order_type, quantity_input, price_input
        )
    except ValidationError as exc:
        _fail(friendly_validation_message(exc))

    (
        validated_symbol,
        validated_side,
        validated_type,
        validated_quantity,
        validated_price,
    ) = validated

    _print_order_summary_rich(
        validated_symbol,
        validated_side,
        validated_type,
        validated_quantity,
        validated_price,
    )

    if not Confirm.ask("Confirm Order?", default=True):
        console.print(Panel("Order cancelled.", title="Cancelled", border_style="yellow"))
        raise typer.Exit(code=0)

    setup_logging()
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
        _fail(friendly_configuration_message(exc))
    except NetworkError as exc:
        _fail(friendly_network_message(exc))
    except OrderError as exc:
        _fail(friendly_order_message(exc))
    except ValidationError as exc:
        _fail(friendly_validation_message(exc))

    _print_order_response_rich(result)
    _success("Order placed successfully.")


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
    Place a market or limit order on Binance Spot testnet.

    Validates input, shows a summary, submits the order, and prints the result.
    """
    _execute_order(symbol, side, order_type, quantity, price)


@app.command("interactive", help="Place an order using an interactive guided flow.")
@app.command("menu", help="Alias for interactive mode.")
def interactive_command() -> None:
    """Run the interactive trading menu."""
    _run_interactive_flow()


if __name__ == "__main__":
    app()
