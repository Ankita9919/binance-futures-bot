from typing import Optional


VALID_SYMBOLS = [
    "BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT",
    "DOGEUSDT", "ADAUSDT", "MATICUSDT", "LTCUSDT", "DOTUSDT"
]

VALID_SIDES = ["BUY", "SELL"]
VALID_ORDER_TYPES = ["MARKET", "LIMIT", "STOP_MARKET"]


class ValidationError(Exception):
    pass


def validate_symbol(symbol: str) -> str:
    symbol = symbol.upper().strip()
    if symbol not in VALID_SYMBOLS:
        raise ValidationError(
            f"Invalid symbol '{symbol}'.\n"
            f"Supported: {', '.join(VALID_SYMBOLS)}"
        )
    return symbol


def validate_side(side: str) -> str:
    side = side.upper().strip()
    if side not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}"
        )
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.upper().strip()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}"
        )
    return order_type


def validate_quantity(quantity: str) -> float:
    try:
        qty = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(f"Invalid quantity '{quantity}'. Must be a positive number.")
    if qty <= 0:
        raise ValidationError(f"Quantity must be greater than 0. Got: {qty}")
    return round(qty, 6)


def validate_price(price: Optional[str], order_type: str) -> Optional[float]:
    if order_type == "MARKET":
        return None  # price not needed for market orders

    if price is None or str(price).strip() == "":
        raise ValidationError(f"Price is required for {order_type} orders.")

    try:
        p = float(price)
    except (ValueError, TypeError):
        raise ValidationError(f"Invalid price '{price}'. Must be a positive number.")

    if p <= 0:
        raise ValidationError(f"Price must be greater than 0. Got: {p}")

    return round(p, 2)


def validate_stop_price(stop_price: Optional[str], order_type: str) -> Optional[float]:
    if order_type != "STOP_MARKET":
        return None

    if stop_price is None or str(stop_price).strip() == "":
        raise ValidationError("Stop price is required for STOP_MARKET orders.")

    try:
        sp = float(stop_price)
    except (ValueError, TypeError):
        raise ValidationError(f"Invalid stop price '{stop_price}'.")

    if sp <= 0:
        raise ValidationError(f"Stop price must be greater than 0. Got: {sp}")

    return round(sp, 2)