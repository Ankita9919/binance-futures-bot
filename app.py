from flask import Flask, render_template, request, jsonify
import os
from dotenv import load_dotenv
from bot import BinanceClient, place_order
from bot.logging_config import setup_logger

load_dotenv()
logger = setup_logger("trading_bot.web")

app = Flask(__name__)


def get_client():
    api_key    = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()
    if not api_key or not api_secret:
        return None
    return BinanceClient(api_key, api_secret)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/ping")
def ping():
    client = get_client()
    if not client:
        return jsonify({"status": "error", "message": "API credentials missing in .env"})
    ok = client.ping()
    return jsonify({"status": "ok" if ok else "error",
                    "message": "Testnet reachable!" if ok else "Testnet unreachable."})


@app.route("/api/account")
def account():
    client = get_client()
    if not client:
        return jsonify({"status": "error", "message": "API credentials missing."})
    try:
        data   = client.get_account()
        assets = [
            {
                "asset":   a["asset"],
                "balance": float(a["walletBalance"]),
                "pnl":     float(a.get("unrealizedProfit", 0))
            }
            for a in data.get("assets", [])
            if float(a.get("walletBalance", 0)) > 0
        ]
        return jsonify({"status": "ok", "assets": assets})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})


@app.route("/api/order", methods=["POST"])
def order():
    client = get_client()
    if not client:
        return jsonify({"status": "error", "message": "API credentials missing."})

    data = request.json
    logger.info("Web order request: %s", data)

    result = place_order(
        client     = client,
        symbol     = data.get("symbol", ""),
        side       = data.get("side", ""),
        order_type = data.get("order_type", ""),
        quantity   = data.get("quantity", ""),
        price      = data.get("price") or None,
        stop_price = data.get("stop_price") or None,
    )

    if result.success:
        d = result.data
        return jsonify({
            "status":       "ok",
            "orderId":      d.get("orderId"),
            "symbol":       d.get("symbol"),
            "side":         d.get("side"),
            "type":         d.get("type"),
            "orderStatus":  d.get("status"),
            "origQty":      d.get("origQty"),
            "executedQty":  d.get("executedQty"),
            "avgPrice":     d.get("avgPrice") or d.get("price"),
        })
    else:
        return jsonify({"status": "error", "message": result.message})


@app.route("/api/logs")
def logs():
    from bot.logging_config import LOG_FILE
    try:
        with open(LOG_FILE, "r") as f:
            lines = f.readlines()[-50:]  # last 50 lines
        return jsonify({"status": "ok", "logs": [l.strip() for l in lines]})
    except FileNotFoundError:
        return jsonify({"status": "ok", "logs": ["No logs yet."]})


if __name__ == "__main__":
    app.run(debug=True, port=5000)