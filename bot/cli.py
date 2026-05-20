"""
CLI entry point for the Binance Futures Testnet Trading Bot.

Usage examples:
    # Market buy
    python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

    # Limit sell
    python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000

    # Stop-market sell (bonus)
    python -m bot.cli --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 65000
"""

import argparse
import json
import sys

from bot.client import BinanceFuturesClient, BinanceClientError
from bot.logging_config import logger
from bot.orders import OrderManager
from bot.validators import ValidationError, validate_all


# ──────────────────────────────────────────────
# Pretty-print helpers
# ──────────────────────────────────────────────

def _print_separator(char: str = "─", width: int = 60) -> None:
    print(char * width)


def _print_summary(params: dict) -> None:
    """Print a human-readable order request summary."""
    _print_separator()
    print("  ORDER REQUEST SUMMARY")
    _print_separator()
    print(f"  Symbol     : {params['symbol']}")
    print(f"  Side       : {params['side']}")
    print(f"  Type       : {params['order_type']}")
    print(f"  Quantity   : {params['quantity']}")
    if params.get("price"):
        print(f"  Price      : {params['price']}")
    if params.get("stop_price"):
        print(f"  Stop Price : {params['stop_price']}")
    _print_separator()


def _print_response(response: dict) -> None:
    """Print key fields from the order response."""
    _print_separator()
    print("  ORDER RESPONSE")
    _print_separator()
    print(f"  Order ID      : {response.get('orderId', 'N/A')}")
    print(f"  Client Order  : {response.get('clientOrderId', 'N/A')}")
    print(f"  Symbol        : {response.get('symbol', 'N/A')}")
    print(f"  Side          : {response.get('side', 'N/A')}")
    print(f"  Type          : {response.get('type', 'N/A')}")
    print(f"  Status        : {response.get('status', 'N/A')}")
    print(f"  Executed Qty  : {response.get('executedQty', 'N/A')}")
    avg_price = response.get("avgPrice") or response.get("price", "N/A")
    print(f"  Avg Price     : {avg_price}")
    _print_separator()


# ──────────────────────────────────────────────
# Argument parsing
# ──────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Place orders on Binance Futures Testnet (USDT-M)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Market BUY:
    python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  Limit SELL:
    python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000

  Stop-Market SELL (bonus):
    python -m bot.cli --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 65000
        """,
    )

    parser.add_argument(
        "--symbol", "-s",
        required=True,
        help="Trading pair symbol, e.g. BTCUSDT",
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        type=str.upper,
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type", "-t",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        type=str.upper,
        help="Order type: MARKET, LIMIT, or STOP_MARKET",
    )
    parser.add_argument(
        "--quantity", "-q",
        required=True,
        help="Order quantity (e.g. 0.001 for BTC)",
    )
    parser.add_argument(
        "--price", "-p",
        default=None,
        help="Limit price — required for LIMIT orders",
    )
    parser.add_argument(
        "--stop-price",
        default=None,
        dest="stop_price",
        help="Stop price — required for STOP_MARKET orders",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Binance API key (overrides BINANCE_API_KEY env var)",
    )
    parser.add_argument(
        "--api-secret",
        default=None,
        help="Binance API secret (overrides BINANCE_API_SECRET env var)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
        help="Print raw JSON response instead of formatted output",
    )

    return parser


# ──────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # 1. Validate inputs
    try:
        params = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValidationError as exc:
        logger.error("Validation failed: %s", exc)
        print(f"\n✗ Validation error: {exc}\n")
        sys.exit(1)

    # 2. Print request summary
    _print_summary(params)

    # 3. Initialise client
    try:
        client = BinanceFuturesClient(
            api_key=args.api_key,
            api_secret=args.api_secret,
        )
    except BinanceClientError as exc:
        logger.error("Client initialisation failed: %s", exc)
        print(f"\n✗ Configuration error: {exc}\n")
        sys.exit(1)

    # 4. Place the order
    order_manager = OrderManager(client)
    try:
        response = order_manager.place_order(
            symbol=params["symbol"],
            side=params["side"],
            order_type=params["order_type"],
            quantity=params["quantity"],
            price=params["price"],
            stop_price=params["stop_price"],
        )
    except BinanceClientError as exc:
        logger.error("Order placement failed: %s", exc)
        print(f"\n✗ Order failed: {exc}\n")
        sys.exit(1)
    except Exception as exc:  # noqa: BLE001
        logger.exception("Unexpected error during order placement")
        print(f"\n✗ Unexpected error: {exc}\n")
        sys.exit(1)

    # 5. Print response
    if args.json_output:
        print(json.dumps(response, indent=2))
    else:
        _print_response(response)
        print("\n✔  Order placed successfully!\n")


if __name__ == "__main__":
    main()
