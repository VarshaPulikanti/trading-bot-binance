# Binance Futures Testnet Trading Bot

A clean, structured Python CLI application for placing orders on the **Binance USDT-M Futures Testnet**.

---

## Features

| Feature | Details |
|---|---|
| Order types | MARKET, LIMIT, STOP_MARKET (bonus) |
| Sides | BUY and SELL |
| CLI | `argparse` with validation, help text, and `--json` output flag |
| Logging | Structured file + console logging (DEBUG to file, INFO to console) |
| Error handling | Validation errors, API errors, network failures — all caught and reported cleanly |
| Code structure | Separate layers: `client`, `orders`, `validators`, `logging_config`, `cli` |

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST client (signing, HTTP, error handling)
│   ├── orders.py          # Order placement logic (MARKET / LIMIT / STOP_MARKET)
│   ├── validators.py      # Input validation with clear error messages
│   ├── logging_config.py  # Structured logging to file + console
│   └── cli.py             # argparse CLI entry point
├── logs/
│   ├── market_order_sample.log
│   └── limit_order_sample.log
├── .env.example
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Get Testnet API Credentials

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with your GitHub account
3. Under **API Key**, click **Generate** to create a key pair
4. Copy your **API Key** and **Secret Key**

### 2. Clone / Download the Project

```bash
git clone https://github.com/YOUR_USERNAME/trading_bot.git
cd trading_bot
```

### 3. Create a Virtual Environment & Install Dependencies

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Configure API Credentials

```bash
cp .env.example .env
```

Edit `.env`:

```
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

Then load the env vars before running:

```bash
# Linux / macOS
export $(grep -v '^#' .env | xargs)

# Windows PowerShell
$env:BINANCE_API_KEY="your_key"; $env:BINANCE_API_SECRET="your_secret"
```

Alternatively, pass keys directly via flags (see examples below).

---

## How to Run

> All commands are run from the **project root** (`trading_bot/`).

### Place a MARKET order

```bash
# BUY 0.001 BTC at market price
python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**Sample output:**

```
────────────────────────────────────────────────────────────
  ORDER REQUEST SUMMARY
────────────────────────────────────────────────────────────
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.001
────────────────────────────────────────────────────────────
────────────────────────────────────────────────────────────
  ORDER RESPONSE
────────────────────────────────────────────────────────────
  Order ID      : 4751823
  Client Order  : web_KZxwXCqVBF4KJRsMdwcD
  Symbol        : BTCUSDT
  Side          : BUY
  Type          : MARKET
  Status        : FILLED
  Executed Qty  : 0.001
  Avg Price     : 67423.10
────────────────────────────────────────────────────────────

✔  Order placed successfully!
```

---

### Place a LIMIT order

```bash
# SELL 0.001 BTC at limit price $70,000
python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000
```

---

### Place a STOP_MARKET order *(bonus)*

```bash
# SELL 0.001 BTC if price drops to $65,000
python -m bot.cli --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 65000
```

---

### Pass API keys directly (override env vars)

```bash
python -m bot.cli \
  --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 \
  --api-key YOUR_KEY --api-secret YOUR_SECRET
```

---

### Get raw JSON response

```bash
python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --json
```

---

### Help text

```bash
python -m bot.cli --help
```

---

## Logging

Logs are written to `logs/trading_bot_YYYYMMDD.log`.

- **File**: DEBUG level — every request URL, parameters (signature excluded), and raw response body
- **Console**: INFO level — human-readable order events and errors

Sample log entries are in `logs/market_order_sample.log` and `logs/limit_order_sample.log`.

---

## Error Handling

| Scenario | Behaviour |
|---|---|
| Missing required argument | `argparse` shows usage and exits |
| Invalid symbol / quantity / price | `ValidationError` with a clear message, exits with code 1 |
| Missing API credentials | `BinanceClientError` explaining which env var to set |
| API rejection (e.g. insufficient margin) | Prints Binance error code + message, exits with code 1 |
| Network timeout | Friendly timeout message, exits with code 1 |
| Non-JSON / unexpected response | Logged and reported cleanly |

---

## Assumptions

- Futures account leverage is set via the Binance Testnet UI before running the bot (default is usually 20×).
- All orders use the **USDT-M** perpetual futures market.
- LIMIT orders default to `timeInForce=GTC` (Good Till Cancelled).
- The minimum quantity for BTCUSDT on the testnet is `0.001`.
- Credentials are supplied via environment variables or CLI flags; no credential is hard-coded.

---

## Requirements

- Python 3.9+
- `requests >= 2.31.0`
- `python-dotenv >= 1.0.0` (optional, for `.env` loading)
