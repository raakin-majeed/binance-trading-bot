# Submission Checklist

| Requirement | Status |
|-------------|--------|
| Spot Testnet authentication | PASS |
| Market order tested | PASS |
| Limit order tested | PASS |
| CLI (`order` command) | PASS |
| Validation | PASS |
| Logging | PASS |
| Error handling | PASS |
| Interactive CLI (bonus) | PASS |
| Streamlit dashboard (bonus) | PASS |
| Sample logs | PASS |
| Screenshots (01–06) | PASS |
| README | PASS |
| Repository ready for submission | PASS |

## Evidence

| Item | Location |
|------|----------|
| MARKET order log excerpt | `sample_logs/market_order.log` |
| LIMIT order log excerpt | `sample_logs/limit_order.log` |
| Connection test | `screenshots/01_connection_success.png` |
| CLI help | `screenshots/02_cli_help.png` |
| MARKET order | `screenshots/03_market_order_success.png` |
| LIMIT order | `screenshots/04_limit_order_success.png` |
| Interactive CLI | `screenshots/05_interactive_cli.png` |
| Streamlit UI | `screenshots/06_streamlit_dashboard.png` |

## Repository

- Backend: `bot/` (`client`, `validators`, `orders`, `logging_config`)
- CLI: `cli.py`
- UI: `app.py`
- Dependencies: `requirements.txt` (`python-binance`, `typer`, `rich`, `streamlit`, `python-dotenv`, `requests`)
- Secrets: `.env.example` template; `.env` gitignored
