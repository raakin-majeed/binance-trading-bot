"""Streamlit web UI for the Binance Spot Testnet trading bot."""

from __future__ import annotations

from typing import Optional

import streamlit as st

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

SYMBOL_OPTIONS = ("BTCUSDT", "ETHUSDT")
SIDE_OPTIONS = ("BUY", "SELL")
ORDER_TYPE_OPTIONS = ("MARKET", "LIMIT")


def _render_order_response(result: dict) -> None:
    """Display normalized order fields."""
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Order ID", display_value(result.get("order_id")))
        st.metric("Status", display_value(result.get("status")))
    with col2:
        st.metric("Executed Quantity", display_value(result.get("executed_qty")))
        st.metric("Average Price", display_value(result.get("avg_price")))


def main() -> None:
    """Run the Streamlit application."""
    st.set_page_config(
        page_title="Binance Trading Bot",
        layout="centered",
    )
    st.title("Binance Trading Bot")
    st.caption("Binance Spot Testnet")

    setup_logging()

    st.header("Order Entry")
    with st.form("order_form", clear_on_submit=False):
        symbol = st.selectbox("Symbol", options=SYMBOL_OPTIONS)
        side = st.selectbox("Side", options=SIDE_OPTIONS)
        order_type = st.selectbox("Order Type", options=ORDER_TYPE_OPTIONS)
        quantity = st.text_input("Quantity", placeholder="e.g. 0.001")
        price: Optional[str] = None
        if order_type == "LIMIT":
            price = st.text_input("Price", placeholder="Required for LIMIT orders")
        submitted = st.form_submit_button("Place Order", type="primary")

    st.header("Order Response")

    if not submitted:
        st.info("Fill in the form above and click **Place Order** to submit.")
        return

    if not quantity or not quantity.strip():
        st.warning("Please enter a quantity.")
        return

    try:
        validated_symbol = validate_symbol(symbol)
        validated_side = validate_side(side)
        validated_type = validate_order_type(order_type)
        validated_quantity = validate_quantity(quantity)
        validated_price = validate_price(price, order_type=validated_type)
    except ValidationError as exc:
        st.error(friendly_validation_message(exc))
        return

    with st.spinner("Placing order on Spot Testnet..."):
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
            st.error(friendly_configuration_message(exc))
            return
        except NetworkError as exc:
            st.error(friendly_network_message(exc))
            return
        except OrderError as exc:
            st.error(friendly_order_message(exc))
            return
        except ValidationError as exc:
            st.error(friendly_validation_message(exc))
            return

    st.success("Order placed successfully.")
    _render_order_response(result)

    with st.expander("Raw API response"):
        st.json(result.get("raw", result))


if __name__ == "__main__":
    main()
