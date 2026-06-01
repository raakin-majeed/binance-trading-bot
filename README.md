# Binance Spot Testnet Trading Bot

A Python trading bot for **Binance Spot Testnet**. It provides a reusable backend package for validated order placement and a Typer-based CLI for placing market and limit orders with structured logging and clear error handling.

> **Disclaimer:** This project is for educational and testnet use only. It does not constitute financial advice. Never use production API keys or real funds without understanding the risks.

---

## Regional Limitation Note

The original assignment requested **Binance Futures Testnet** integration. The Futures testnet endpoint (`https://testnet.binancefuture.com`) is reachable, but **valid Futures Testnet API credentials could not be obtained from our region** due to regional restrictions.

This repository was refactored to use **Binance Spot Testnet** (`https://testnet.binance.vision`) with working Spot Testnet API credentials. The **architecture remains identical**:

- Validated CLI workflow
- Authenticated API integration via `python-binance`
- Market order placement
- Limit order placement
- Rotating file logging and console warnings
- Custom exception mapping for CLI compatibility

---

## Overview

This bot connects to the [Binance Spot Testnet](https://testnet.binance.vision/) using the [`python-binance`](https://github.com/sammchardy/python-binance) library. Orders are validated locally before submission, logged to a rotating file, and returned in a normalized response format suitable for scripting or extension.

The CLI wraps the backend with a simple workflow: validate inputs, display an order summary, submit the order, and print key execution fields (order ID, status, executed quantity, average price).

---

## Features

- **Spot testnet** integration via `python-binance` `Client`
- **Market and limit orders** (`BUY` / `SELL`)
- **Input validation** for symbol, side, order type, quantity, and price
- **Normalized API responses** with stable dictionary keys (including safe `avg_price` handling)
- **Structured logging** with rotating file handler and console warnings
- **Typer CLI** with colored success and error output
- **Custom exceptions** for configuration, validation, network, and order errors
- **Environment-based credentials** via `.env` (never committed)

---

## Architecture

The project separates concerns into a small backend package and a thin CLI layer.

| Module | Responsibility |
|--------|----------------|
| `bot/client.py` | Loads credentials, creates cached Spot testnet `Client` |
| `bot/validators.py` | Validates symbols, sides, order types, quantities, and prices |
| `bot/orders.py` | Places market/limit orders, handles API errors, normalizes responses |
| `bot/logging_config.py` | Configures rotating file and console log handlers |
| `cli.py` | Typer command-line interface for order placement |

**Order flow**

```
CLI / Library
    → validators (local checks)
    → client.get_client() (authenticated Spot Client)
    → orders.place_*_order() → client.create_order()
    → Binance Spot Testnet API
    → normalized response dict
```

---

## Project tree

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py
│   ├── logging_config.py
│   ├── orders.py
│   └── validators.py
├── cli.py
├── sample_logs/
│   ├── market_order.log
│   └── limit_order.log
├── screenshots/
│   ├── README.md
│   ├── 01_connection_success.png
│   ├── 02_cli_help.png
│   ├── 03_market_order_success.png
│   └── 04_limit_order_success.png
├── .env.example
├── .gitignore
├── requirements.txt
├── SUBMISSION_CHECKLIST.md
└── README.md
```

Runtime artifacts (not committed):

```
logs/
└── trading_bot.log
```

Submission artifacts (committed for review):

```
sample_logs/    # excerpted MARKET and LIMIT order log entries
screenshots/    # terminal captures of successful tests
```

---

## Installation

### Prerequisites

- Python **3.11+**
- A [Binance Spot Testnet](https://testnet.binance.vision/) account with API keys

### Steps

1. **Clone the repository**

   ```bash
   git clone <your-repo-url>
   cd trading_bot
   ```

2. **Create and activate a virtual environment**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

---

## Configuration

1. Copy the example environment file:

   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and set your Spot testnet credentials:

   ```env
   BINANCE_API_KEY=your_spot_testnet_api_key
   BINANCE_API_SECRET=your_spot_testnet_api_secret
   ```

3. Ensure `.env` is never committed (it is listed in `.gitignore`).

| Variable | Description |
|----------|-------------|
| `BINANCE_API_KEY` | Binance Spot testnet API key |
| `BINANCE_API_SECRET` | Binance Spot testnet API secret |

The client is configured for Spot testnet:

```python
client = Client(api_key, api_secret)
client.API_URL = "https://testnet.binance.vision/api"
```

---

## Testnet setup

1. Open [Binance Spot Testnet](https://testnet.binance.vision/).
2. Log in and create an API key from the testnet dashboard.
3. Copy the **API Key** and **Secret** into your local `.env` file.
4. Fund your testnet wallet if needed (testnet assets have no real value).
5. Verify connectivity (optional):

   ```bash
   python -c "from bot.client import get_client; print(get_client().get_server_time())"
   ```

6. Place a small test order (see examples below).

---

## Usage

Run commands from the project root with your virtual environment activated.

### General syntax

```bash
python cli.py order \
  --symbol <SYMBOL> \
  --side <BUY|SELL> \
  --type <MARKET|LIMIT> \
  --quantity <QTY> \
  [--price <PRICE>]
```

| Option | Required | Description |
|--------|----------|-------------|
| `--symbol` | Yes | Trading pair (e.g. `BTCUSDT`) |
| `--side` | Yes | `BUY` or `SELL` |
| `--type` | Yes | `MARKET` or `LIMIT` |
| `--quantity` | Yes | Positive order quantity |
| `--price` | Limit only | Limit price (required for `LIMIT`) |

On success, the CLI prints:

- Order ID  
- Status  
- Executed Quantity  
- Average Price  

Errors are shown in **red**; success messages in **green**.

---

## Examples

### Market Buy

```bash
python cli.py order \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.001
```

### Market Sell

```bash
python cli.py order \
  --symbol BTCUSDT \
  --side SELL \
  --type MARKET \
  --quantity 0.001
```

### Limit Buy

```bash
python cli.py order \
  --symbol BTCUSDT \
  --side BUY \
  --type LIMIT \
  --quantity 0.001 \
  --price 50000
```

### Limit Sell

```bash
python cli.py order \
  --symbol BTCUSDT \
  --side SELL \
  --type LIMIT \
  --quantity 0.001 \
  --price 70000
```

### Help command

Root help:

```bash
python cli.py --help
```

Order command help:

```bash
python cli.py order --help
```

---

## Logging

Logging is configured in `bot/logging_config.py` and initialized when you run the CLI or call `setup_logging()` / `get_logger()`.

| Setting | Value |
|---------|--------|
| Logger name | `trading_bot` |
| Log file | `logs/trading_bot.log` |
| File level | `DEBUG` |
| Console level | `WARNING` |
| Rotation | 5 MB max per file, 3 backups |

The `logs/` directory is created automatically on first run. Detailed request and response information is written to the log file; only warnings and errors appear on the console by default.

Example log line format:

```
2026-06-01 12:00:00 | INFO     | trading_bot.bot.orders | Order request: {...}
```

Sample excerpts for submission are in `sample_logs/market_order.log` and `sample_logs/limit_order.log`.

---

## Assumptions

- **Regional limitation:** The original assignment targeted Binance Futures Testnet. Futures testnet credentials were unavailable in our region; **Spot Testnet** is used instead with the same layered architecture (client, validators, orders, logging, CLI).
- You are trading **Spot** pairs (e.g. `BTCUSDT`), not USDT-M or COIN-M futures.
- All orders are sent to the **Spot testnet** endpoint; there is no mainnet switch in this project.
- Limit orders use `timeInForce=GTC` (Good Till Cancel).
- Spot API responses may omit `avgPrice`; the bot derives it from `fills` or cumulative quote fields when possible, otherwise returns `"0"`.
- Symbol, quantity, and price precision must meet Binance exchange rules; local validation checks format and positivity but does not fetch `exchangeInfo` filters.
- API keys are stored in `.env` on the local machine and are not logged by the application.
- You run commands from the project root so project-relative paths (`logs/`, `.env`) resolve correctly.

---

## Programmatic usage

You can import the backend without the CLI:

```python
from bot import setup_logging, place_market_order

setup_logging()
result = place_market_order("BTCUSDT", "BUY", 0.001)
print(result["order_id"], result["status"], result["avg_price"])
```

---

## Error handling

| Exception | When it occurs |
|-----------|----------------|
| `ValidationError` | Invalid symbol, side, type, quantity, or price |
| `ConfigurationError` | Missing `BINANCE_API_KEY` or `BINANCE_API_SECRET` |
| `OrderError` | Binance API rejected or failed the order |
| `NetworkError` | Connection or request failure reaching Binance |

The CLI catches these and exits with a non-zero status code and a colored error message.

---

## Dependencies

See `requirements.txt`:

- `python-binance` — Binance Spot REST API client
- `typer[all]` — CLI framework (includes Rich for formatting)
- `python-dotenv` — Load `.env` configuration
- `requests` — HTTP layer (used by the client)

---

## License

Add your license here (e.g. MIT).
