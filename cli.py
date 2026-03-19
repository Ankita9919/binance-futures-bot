#!/usr/bin/env python3
"""
MidSem Rush Trading Bot — CLI Entry Point
Binance Futures Testnet (USDT-M)
"""

import argparse
import os
import sys

from dotenv import load_dotenv

from bot import BinanceClient, place_order
from bot.logging_config import setup_logger

load_dotenv()
logger = setup_logger("trading_bot.cli")


def get_credentials():
    api_key    = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        logger.error("API credentials missing. Set BINANCE_API_KEY and BINANCE_API_SECRET in .env")
        print("\n❌  Missing API credentials.")
        print("    Create a .env file with:")
        print("    BINANCE_API_KEY=your_key")
        print("    BINANCE_API_SECRET=your_secret\n")
        sys.exit(1)

    return api_key, api_secret


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="🤖 Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="""
Examples:
  # Market BUY
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

  # Limit SELL
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3200

  # Stop-Market BUY
  python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.01 --stop-price 95000

  # Check account balance
  python cli.py --account
        """
    )

    parser.add_argument("--symbol",     type=str, help="Trading pair (e.g. BTCUSDT)")
    parser.add_argument("--side",       type=str, help="BUY or SELL")
    parser.add_argument("--type",       type=str, dest="order_type", help="MARKET / LIMIT / STOP_MARKET")
    parser.add_argument("--quantity",   type=str, help="Order quantity")
    parser.add_argument("--price",      type=str, help="Limit price (required for LIMIT orders)")
    parser.add_argument("--stop-price", type=str, dest="stop_price", help="Stop price (required for STOP_MARKET)")
    parser.add_argument("--account",    action="store_true", help="Show account balances")
    parser.add_argument("--ping",       action="store_true", help="Ping testnet to check connectivity")

    return parser


def main():
    parser = build_parser()
    args   = parser.parse_args()

    api_key, api_secret = get_credentials()
    client = BinanceClient(api_key, api_secret)

    # ── PING ──
    if args.ping:
        ok = client.ping()
        print("✅  Testnet reachable!" if ok else "❌  Testnet unreachable.")
        return

    # ── ACCOUNT ──
    if args.account:
        try:
            data   = client.get_account()
            assets = [a for a in data.get("assets", []) if float(a.get("walletBalance", 0)) > 0]
            print("\n─" * 25)
            print("  💼  ACCOUNT BALANCES")
            print("─" * 25)
            if assets:
                for a in assets:
                    print(f"  {a['asset']:<8}: {float(a['walletBalance']):.4f}  (unrealized PnL: {float(a.get('unrealizedProfit',0)):.4f})")
            else:
                print("  No assets with balance found.")
            print("─" * 25 + "\n")
        except Exception as e:
            print(f"\n❌  Could not fetch account: {e}\n")
        return

    # ── ORDER ──
    required = ["symbol", "side", "order_type", "quantity"]
    missing  = [r for r in required if not getattr(args, r, None)]
    if missing:
        print(f"\n❌  Missing required arguments: {', '.join('--'+m.replace('_','-') for m in missing)}")
        print("    Run:  python cli.py --help\n")
        sys.exit(1)

    result = place_order(
        client     = client,
        symbol     = args.symbol,
        side       = args.side,
        order_type = args.order_type,
        quantity   = args.quantity,
        price      = args.price,
        stop_price = args.stop_price,
    )

    result.print_summary()
    sys.exit(0 if result.success else 1)


if __name__ == "__main__":
    main()