# Screenshots

This folder contains terminal screenshots that document successful end-to-end testing of the Binance Spot Testnet trading bot.

Add or replace PNG files here before submission. Each image should be a clear capture of the corresponding test run from your local environment.

## Required screenshots

| File | Description |
|------|-------------|
| `01_connection_success.png` | Spot Testnet authentication / connection test succeeds (API reachable and credentials valid). |
| `02_cli_help.png` | CLI help output (`python cli.py --help` and/or `python cli.py order --help`). |
| `03_market_order_success.png` | Successful MARKET order via the CLI, including order summary and result fields. |
| `04_limit_order_success.png` | Successful LIMIT order via the CLI, including order summary and result fields. |

## Notes

- Do not commit API keys or secrets in screenshots; crop or redact if needed.
- Filenames must match the list above so reviewers can find each test quickly.
- Pair screenshots with sample logs in `sample_logs/` for logging verification.
