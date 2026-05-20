"""
Order placement logic for Binance Futures Testnet.

Supported order types:
  - MARKET
  - LIMIT
  - STOP_MARKET  (bonus third type)
"""

from typing import Optional

from bot.client import BinanceFuturesClient, BinanceClientError
from bot.logging_config import logger


class OrderManager:
    """Wraps the raw client to build and submit typed order payloads."""

    def __init__(self, client: BinanceFuturesClient) -> None:
        self.client = client

    # ------------------------------------------------------------------
    # Internal builders
    # ------------------------------------------------------------------

    def _base_params(self, symbol: str, side: str, quantity: float) -> dict:
        return {
            "symbol": symbol,
            "side": side,
            "quantity": quantity,
        }

    # ------------------------------------------------------------------
    # Public order methods
    # ------------------------------------------------------------------

    def place_market_order(self, symbol: str, side: str, quantity: float) -> dict:
        """Place a MARKET order."""
        params = self._base_params(symbol, side, quantity)
        params["type"] = "MARKET"

        logger.info(
            "Placing MARKET order | symbol=%s side=%s qty=%s",
            symbol, side, quantity,
        )
        result = self.client.place_order(params)
        logger.info("MARKET order placed successfully | orderId=%s status=%s", result.get("orderId"), result.get("status"))
        return result

    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        time_in_force: str = "GTC",
    ) -> dict:
        """Place a LIMIT order."""
        params = self._base_params(symbol, side, quantity)
        params.update(
            {
                "type": "LIMIT",
                "price": price,
                "timeInForce": time_in_force,
            }
        )

        logger.info(
            "Placing LIMIT order | symbol=%s side=%s qty=%s price=%s tif=%s",
            symbol, side, quantity, price, time_in_force,
        )
        result = self.client.place_order(params)
        logger.info("LIMIT order placed successfully | orderId=%s status=%s", result.get("orderId"), result.get("status"))
        return result

    def place_stop_market_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        stop_price: float,
    ) -> dict:
        """Place a STOP_MARKET order (bonus order type)."""
        params = self._base_params(symbol, side, quantity)
        params.update(
            {
                "type": "STOP_MARKET",
                "stopPrice": stop_price,
            }
        )

        logger.info(
            "Placing STOP_MARKET order | symbol=%s side=%s qty=%s stopPrice=%s",
            symbol, side, quantity, stop_price,
        )
        result = self.client.place_order(params)
        logger.info("STOP_MARKET order placed successfully | orderId=%s status=%s", result.get("orderId"), result.get("status"))
        return result

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
    ) -> dict:
        """Unified entry-point: dispatch to the correct order method."""
        if order_type == "MARKET":
            return self.place_market_order(symbol, side, quantity)
        elif order_type == "LIMIT":
            return self.place_limit_order(symbol, side, quantity, price)
        elif order_type == "STOP_MARKET":
            return self.place_stop_market_order(symbol, side, quantity, stop_price)
        else:
            raise BinanceClientError(f"Unsupported order type: {order_type}")
