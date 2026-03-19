import hashlib
import hmac
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from .logging_config import setup_logger

logger = setup_logger("trading_bot.client")

BASE_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    pass


class BinanceClient:
    def __init__(self, api_key: str, api_secret: str):
        self.api_key    = api_key
        self.api_secret = api_secret
        self.session    = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })
        logger.debug("BinanceClient initialized with testnet: %s", BASE_URL)

    # ── SIGNATURE ──────────────────────────────────────────────
    def _sign(self, params: Dict[str, Any]) -> str:
        query = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        return signature

    def _timestamp(self) -> int:
        return int(time.time() * 1000)

    # ── REQUEST ────────────────────────────────────────────────
    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict] = None,
        signed: bool = False,
    ) -> Dict:
        params = params or {}

        if signed:
            params["timestamp"] = self._timestamp()
            params["signature"] = self._sign(params)

        url = BASE_URL + endpoint
        logger.debug("REQUEST  %s %s | params: %s", method.upper(), url, params)

        try:
            if method.upper() == "GET":
                resp = self.session.get(url, params=params, timeout=10)
            elif method.upper() == "POST":
                resp = self.session.post(url, data=params, timeout=10)
            elif method.upper() == "DELETE":
                resp = self.session.delete(url, params=params, timeout=10)
            else:
                raise BinanceClientError(f"Unsupported HTTP method: {method}")

            logger.debug("RESPONSE %s | body: %s", resp.status_code, resp.text[:500])

            data = resp.json()

            if resp.status_code != 200:
                code = data.get("code", resp.status_code)
                msg  = data.get("msg", resp.text)
                logger.error("API Error %s: %s", code, msg)
                raise BinanceClientError(f"API Error {code}: {msg}")

            return data

        except requests.exceptions.ConnectionError:
            logger.error("Network error: unable to reach %s", BASE_URL)
            raise BinanceClientError("Network error: could not connect to Binance Testnet.")
        except requests.exceptions.Timeout:
            logger.error("Request timed out.")
            raise BinanceClientError("Request timed out. Try again.")
        except requests.exceptions.RequestException as e:
            logger.error("Request failed: %s", str(e))
            raise BinanceClientError(f"Request failed: {e}")

    # ── PUBLIC ─────────────────────────────────────────────────
    def ping(self) -> bool:
        try:
            self._request("GET", "/fapi/v1/ping")
            logger.info("Ping successful — testnet is reachable.")
            return True
        except BinanceClientError:
            return False

    def get_exchange_info(self) -> Dict:
        return self._request("GET", "/fapi/v1/exchangeInfo")

    # ── ACCOUNT ────────────────────────────────────────────────
    def get_account(self) -> Dict:
        return self._request("GET", "/fapi/v2/account", signed=True)

    # ── ORDERS ─────────────────────────────────────────────────
    def place_order(self, params: Dict[str, Any]) -> Dict:
        logger.info("Placing order: %s", params)
        result = self._request("POST", "/fapi/v1/order", params=params, signed=True)
        logger.info("Order placed successfully: orderId=%s status=%s",
                    result.get("orderId"), result.get("status"))
        return result

    def get_order(self, symbol: str, order_id: int) -> Dict:
        return self._request("GET", "/fapi/v1/order",
                             params={"symbol": symbol, "orderId": order_id},
                             signed=True)

    def cancel_order(self, symbol: str, order_id: int) -> Dict:
        return self._request("DELETE", "/fapi/v1/order",
                             params={"symbol": symbol, "orderId": order_id},
                             signed=True)