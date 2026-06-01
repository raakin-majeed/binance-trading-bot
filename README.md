# Binance Spot Testnet Trading Bot

Python trading bot for Binance Spot Testnet with a layered backend, Typer CLI, and Streamlit dashboard. Supports validated market and limit orders, structured logging, and normalized API responses.

> **Disclaimer:** Testnet and educational use only. Not financial advice.

---

## Description

The application validates order input, authenticates against Spot Testnet, places orders through the Binance REST API, and returns a consistent response shape for CLI and UI consumers. Core trading logic lives in the `bot` package; interfaces call that package directly.

---

## Regional Limitation Note

The assignment specified Binance Futures Testnet. The Futures testnet endpoint was reachable during development, but Futures Testnet API credentials could not be issued in the testing environment. Spot Testnet was used for end-to-end validation and demonstration. Layered architecture (client, validation, orders, logging) was kept the same; only the exchange API integration targets Spot (`create_order`) instead of Futures (`new_order`).

---

## Features

### Core Features

| Feature | Description |
|---------|-------------|
| Market orders | `BUY` / `SELL` market execution |
| Limit orders | `GTC` limit orders with price |
| Validation | Symbol, side, type, quantity, and price rules |
| Logging | Rotating file log and console warnings |
| Spot Testnet | `python-binance` client with testnet `API_URL` |
| Error handling | `ValidationError`, `ConfigurationError`, `OrderError`, `NetworkError` |

### Bonus Features

| Feature | Description |
|---------|-------------|
| Interactive CLI | Guided flow via `python cli.py interactive` or `menu` |
| Rich CLI output | Panels, tables, and formatted success/error messages |
| Streamlit dashboard | Web form for order entry and results (`app.py`) |

---

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│ CLI / UI Layer                                               │
│   cli.py (Typer + Rich)    app.py (Streamlit)                │
│   presentation.py (user-facing error text)                   │
└────────────────────────────┬─────────────────────────────────┘
                             │
┌────────────────────────────▼─────────────────────────────────┐
│ Validation Layer — bot/validators.py                         │
│   validate_symbol, validate_side, validate_order_type,     │
│   validate_quantity, validate_price                          │
└────────────────────────────┬─────────────────────────────────┘
                             │
┌────────────────────────────▼─────────────────────────────────┐
│ Order Layer — bot/orders.py                                  │
│   place_market_order, place_limit_order, place_order           │
│   Response normalization and exception mapping               │
└────────────────────────────┬─────────────────────────────────┘
                             │
┌────────────────────────────▼─────────────────────────────────┐
│ API Client Layer — bot/client.py                             │
│   get_client() → python-binance Client (Spot Testnet)         │
└────────────────────────────┬─────────────────────────────────┘
                             │
┌────────────────────────────▼─────────────────────────────────┐
│ Logging Layer — bot/logging_config.py                        │
│   setup_logging(), get_logger() → logs/trading_bot.log       │
└──────────────────────────────────────────────────────────────┘
```

---

## Installation

**Requirements:** Python 3.11+, Binance Spot Testnet API keys from [testnet.binance.vision](https://testnet.binance.vision/)

```bash
git clone <repository-url>
cd trading_bot
python3 -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

---

## Configuration

Copy the example environment file and add Spot Testnet credentials:

```bash
cp .env.example .env
```

| Variable | Description |
|----------|-------------|
| `BINANCE_API_KEY` | Spot Testnet API key |
| `BINANCE_API_SECRET` | Spot Testnet API secret |

```env
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

`.env` is excluded from version control via `.gitignore`.

Client initialization (see `bot/client.py`):

```python
client = Client(api_key, api_secret)
client.API_URL = "https://testnet.binance.vision/api"
```

---

## Usage

### Market order

```bash
python cli.py order \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.001
```

### Limit order

```bash
python cli.py order \
  --symbol BTCUSDT \
  --side BUY \
  --type LIMIT \
  --quantity 0.001 \
  --price 70000
```

### Interactive CLI

```bash
python cli.py interactive
```

Alias: `python cli.py menu`

### Streamlit dashboard

```bash
streamlit run app.py
```

Default URL: `http://localhost:8501`

### CLI help

```bash
python cli.py --help
python cli.py order --help
```

---

## Logging

| Setting | Value |
|---------|--------|
| Logger name | `trading_bot` |
| Log file | `logs/trading_bot.log` (created at runtime) |
| File level | DEBUG |
| Console level | WARNING |
| Rotation | 5 MB per file, 3 backups |

Each order logs the request payload and raw API response at INFO level.

**Sample logs** (committed for review):

| File | Contents |
|------|----------|
| `sample_logs/market_order.log` | Client init, MARKET request, response |
| `sample_logs/limit_order.log` | Client init, LIMIT request, response |

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py
│   ├── logging_config.py
│   ├── orders.py
│   └── validators.py
├── sample_logs/
│   ├── market_order.log
│   └── limit_order.log
├── screenshots/
│   ├── README.md
│   ├── 01_connection_success.png
│   ├── 02_cli_help.png
│   ├── 03_market_order_success.png
│   ├── 04_limit_order_success.png
│   ├── 05_interactive_cli.png
│   └── 06_streamlit_dashboard.png
├── app.py
├── cli.py
├── presentation.py
├── .env.example
├── .gitignore
├── requirements.txt
├── SUBMISSION_CHECKLIST.md
└── README.md
```

Runtime (not committed): `logs/trading_bot.log`, `.env`, `.venv/`

---

## Screenshots

| File | Description |
|------|-------------|
| `01_connection_success.png` | Spot Testnet authentication |
| `02_cli_help.png` | CLI help output |
| `03_market_order_success.png` | MARKET order via CLI |
| `04_limit_order_success.png` | LIMIT order via CLI |
| `05_interactive_cli.png` | Interactive CLI flow |
| `06_streamlit_dashboard.png` | Streamlit order entry and response |

---

## Assumptions

- Spot Testnet only; no mainnet or Futures endpoint toggle.
- Limit orders use `timeInForce=GTC`.
- Validation does not query `exchangeInfo` for lot size or tick size.
- Commands are run from the project root.
- API credentials are stored in `.env` and are not written to logs.

---

## Dependencies

| Package | Purpose |
|---------|---------|
| `python-binance` | Spot REST API client |
| `typer[all]` | CLI framework |
| `rich` | CLI formatting (bonus) |
| `streamlit` | Web UI (bonus) |
| `python-dotenv` | Environment file loading |
| `requests` | HTTP (used by client) |

---

## Submission Checklist

| Requirement | Status |
|-------------|--------|
| Spot Testnet authentication | Complete |
| Market orders | Complete |
| Limit orders | Complete |
| CLI (`order` command) | Complete |
| Input validation | Complete |
| Logging | Complete |
| Error handling | Complete |
| Interactive CLI (bonus) | Complete |
| Streamlit dashboard (bonus) | Complete |
| Sample logs | Complete |
| Screenshots | Complete |
| Documentation | Complete |

---

## Error Handling

| Exception | Cause |
|-----------|--------|
| `ValidationError` | Invalid input |
| `ConfigurationError` | Missing or empty API keys |
| `OrderError` | Binance API rejection |
| `NetworkError` | Connection or transport failure |

CLI and Streamlit surface friendly messages via `presentation.py`.
