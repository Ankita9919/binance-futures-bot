# 🤖 Binance Futures Testnet Trading Bot

A clean, structured Python trading bot for placing orders on **Binance Futures Testnet (USDT-M)** via CLI.

---

## 📁 Project Structure

```
trading_bot/
  bot/
    __init__.py          # Package exports
    client.py            # Binance API client wrapper
    orders.py            # Order placement logic
    validators.py        # Input validation
    logging_config.py    # Logging setup
  cli.py                 # CLI entry point
  .env                   # API credentials (not committed)
  README.md
  requirements.txt
  logs/                  # Auto-generated log files
```

---

## ⚙️ Setup

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/trading-bot.git
cd trading-bot
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Get Binance Testnet credentials
- Register at: https://testnet.binancefuture.com
- Go to **API Management** → Generate key pair

### 4. Create `.env` file
```env
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
```

---

## 🚀 How to Run

### Check connectivity
```bash
python cli.py --ping
```

### Check account balance
```bash
python cli.py --account
```

### Place a MARKET BUY order
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Place a LIMIT SELL order
```bash
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3200
```

### Place a STOP_MARKET order (Bonus)
```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.01 --stop-price 95000
```

---

## 📤 Sample Output

```
──────────────────────────────────────────────────
  📤  ORDER REQUEST SUMMARY
──────────────────────────────────────────────────
  symbol        : BTCUSDT
  side          : BUY
  type          : MARKET
  quantity      : 0.01
──────────────────────────────────────────────────

──────────────────────────────────────────────────
  ✅  ORDER PLACED SUCCESSFULLY
──────────────────────────────────────────────────
  Order ID    : 3187432910
  Symbol      : BTCUSDT
  Side        : BUY
  Type        : MARKET
  Status      : FILLED
  Quantity    : 0.01
  Executed    : 0.01
  Avg Price   : 96432.10
──────────────────────────────────────────────────
```

---

## 📋 Supported Symbols
`BTCUSDT` `ETHUSDT` `BNBUSDT` `SOLUSDT` `XRPUSDT`
`DOGEUSDT` `ADAUSDT` `MATICUSDT` `LTCUSDT` `DOTUSDT`

---

## 📝 Assumptions
- All orders are placed on **Binance Futures Testnet** only
- `LIMIT` orders use `timeInForce=GTC` (Good Till Cancelled) by default
- `STOP_MARKET` is included as the bonus third order type
- Symbols are validated against a whitelist to prevent typos
- Logs are saved in `logs/trading_bot_YYYYMMDD.log`

---

## 📦 Dependencies
| Package | Purpose |
|---------|---------|
| `requests` | HTTP calls to Binance REST API |
| `python-dotenv` | Load API keys from `.env` |

---

*© 2025 · Ankita Mandal · Built for Anything AI Application Task*