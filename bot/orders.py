from typing import Optional, Dict, Any

from .client import BinanceClient, BinanceClientError
from .validators import (
    validate_symbol, validate_side, validate_order_type,
    validate_quantity, validate_price, validate_stop_price,
    ValidationError
)
from .logging_config import setup_logger

logger = setup_logger("trading_bot.orders")


class OrderResult:
    def __init__(self, success: bool, data: Dict[str, Any], message: str):
        self.success = success
        self.data    = data
        self.message = message

    def print_summary(self):
        if self.success:
            d = self.data
            print("\n" + "─" * 50)
            print("  ✅  ORDER PLACED SUCCESSFULLY")
            print("─" * 50)
            print(f"  Order ID    : {d.get('orderId', 'N/A')}")
            print(f"  Symbol      : {d.get('symbol', 'N/A')}")
            print(f"  Side        : {d.get('side', 'N/A')}")
            print(f"  Type        : {d.get('type', 'N/A')}")
            print(f"  Status      : {d.get('status', 'N/A')}")
            print(f"  Quantity    : {d.get('origQty', 'N/A')}")
            print(f"  Executed    : {d.get('executedQty', '0')}")
            avg = d.get('avgPrice') or d.get('price', 'N/A')
            print(f"  Avg Price   : {avg}")
            print(f"  Time        : {d.get('updateTime', 'N/A')}")
            print("─" * 50 + "\n")
        else:
            print("\n" + "─" * 50)
            print("  ❌  ORDER FAILED")
            print("─" * 50)
            print(f"  Reason: {self.message}")
            print("─" * 50 + "\n")


def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None,
) -> OrderResult:

    # ── VALIDATE ──
    try:
        symbol     = validate_symbol(symbol)
        side       = validate_side(side)
        order_type = validate_order_type(order_type)
        qty        = validate_quantity(quantity)
        prc        = validate_price(price, order_type)
        stp        = validate_stop_price(stop_price, order_type)
    except ValidationError as e:
        logger.warning("Validation failed: %s", str(e))
        return OrderResult(False, {}, str(e))

    # ── BUILD PARAMS ──
    params: Dict[str, Any] = {
        "symbol":   symbol,
        "side":     side,
        "type":     order_type,
        "quantity": qty,
    }

    if order_type == "LIMIT":
        params["price"]      = prc
        params["timeInForce"] = "GTC"

    if order_type == "STOP_MARKET":
        params["stopPrice"] = stp

    # ── PRINT REQUEST SUMMARY ──
    print("\n" + "─" * 50)
    print("  📤  ORDER REQUEST SUMMARY")
    print("─" * 50)
    for k, v in params.items():
        print(f"  {k:<14}: {v}")
    print("─" * 50)

    logger.info("Order request: %s", params)

    # ── PLACE ──
    try:
        response = client.place_order(params)
        return OrderResult(True, response, "Order placed successfully.")
    except BinanceClientError as e:
        logger.error("Order placement failed: %s", str(e))
        return OrderResult(False, {}, str(e))