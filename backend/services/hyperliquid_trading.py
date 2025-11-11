"""
Hyperliquid Real Trading Service
Executes actual orders on Hyperliquid exchange
"""
import ccxt
import logging
from typing import Optional, Dict, Any
from decimal import Decimal
import os

logger = logging.getLogger(__name__)

class HyperliquidTrader:
    """Real trading on Hyperliquid exchange"""

    def __init__(self, private_key: str, testnet: bool = False):
        """
        Initialize Hyperliquid trader

        Args:
            private_key: Ethereum private key (0x...)
            testnet: Use testnet if True
        """
        self.private_key = private_key
        self.testnet = testnet
        self.exchange = None
        self._initialize_exchange()

    def _initialize_exchange(self):
        """Initialize CCXT Hyperliquid exchange with authentication"""
        try:
            self.exchange = ccxt.hyperliquid({
                'walletAddress': self._get_wallet_address(),
                'privateKey': self.private_key,
                'testnet': self.testnet,
                'enableRateLimit': True,
            })

            # Test connection
            self.exchange.load_markets()
            logger.info(f"Hyperliquid {'testnet' if self.testnet else 'mainnet'} initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize Hyperliquid: {e}")
            raise

    def _get_wallet_address(self) -> str:
        """Derive wallet address from private key"""
        try:
            from eth_account import Account
            account = Account.from_key(self.private_key)
            return account.address
        except ImportError:
            # Fallback: CCXT will derive it
            return None

    def place_market_order(self, symbol: str, side: str, quantity: float) -> Optional[Dict[str, Any]]:
        """
        Place market order on Hyperliquid

        Args:
            symbol: Trading pair (e.g., 'BTC/USDC:USDC')
            side: 'buy' or 'sell'
            quantity: Order size

        Returns:
            Order result or None if failed
        """
        try:
            if not self.exchange:
                self._initialize_exchange()

            logger.info(f"Placing {side.upper()} order: {quantity} {symbol}")

            # Place market order
            order = self.exchange.create_market_order(
                symbol=symbol,
                side=side.lower(),
                amount=quantity,
            )

            logger.info(f"Order placed successfully: {order.get('id')}")
            return order

        except Exception as e:
            logger.error(f"Failed to place order: {e}")
            return None

    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float) -> Optional[Dict[str, Any]]:
        """
        Place limit order on Hyperliquid

        Args:
            symbol: Trading pair (e.g., 'BTC/USDC:USDC')
            side: 'buy' or 'sell'
            quantity: Order size
            price: Limit price

        Returns:
            Order result or None if failed
        """
        try:
            if not self.exchange:
                self._initialize_exchange()

            logger.info(f"Placing {side.upper()} limit order: {quantity} {symbol} @ {price}")

            order = self.exchange.create_limit_order(
                symbol=symbol,
                side=side.lower(),
                amount=quantity,
                price=price,
            )

            logger.info(f"Limit order placed successfully: {order.get('id')}")
            return order

        except Exception as e:
            logger.error(f"Failed to place limit order: {e}")
            return None

    def get_balance(self) -> Dict[str, float]:
        """Get account balance"""
        try:
            if not self.exchange:
                self._initialize_exchange()

            balance = self.exchange.fetch_balance()
            return {
                'USDC': float(balance.get('USDC', {}).get('free', 0)),
                'total': float(balance.get('total', {}).get('USDC', 0)),
            }

        except Exception as e:
            logger.error(f"Failed to fetch balance: {e}")
            return {'USDC': 0, 'total': 0}

    def get_positions(self) -> list:
        """Get open positions"""
        try:
            if not self.exchange:
                self._initialize_exchange()

            positions = self.exchange.fetch_positions()
            return [p for p in positions if float(p.get('contracts', 0)) != 0]

        except Exception as e:
            logger.error(f"Failed to fetch positions: {e}")
            return []

    def close_position(self, symbol: str) -> bool:
        """Close position by placing opposite order"""
        try:
            positions = self.get_positions()
            for pos in positions:
                if pos.get('symbol') == symbol:
                    size = abs(float(pos.get('contracts', 0)))
                    side = 'sell' if pos.get('side') == 'long' else 'buy'

                    result = self.place_market_order(symbol, side, size)
                    return result is not None

            logger.warning(f"No position found for {symbol}")
            return False

        except Exception as e:
            logger.error(f"Failed to close position: {e}")
            return False


# Global trader instance (initialized with config)
_trader_instance: Optional[HyperliquidTrader] = None


def get_hyperliquid_trader(private_key: str = None, testnet: bool = False) -> Optional[HyperliquidTrader]:
    """Get or create Hyperliquid trader instance"""
    global _trader_instance

    if private_key is None:
        private_key = os.getenv("HYPERLIQUID_PRIVATE_KEY")

    if not private_key or private_key in ["", "your-private-key-here"]:
        logger.warning("No valid Hyperliquid private key configured")
        return None

    if _trader_instance is None:
        _trader_instance = HyperliquidTrader(private_key, testnet)

    return _trader_instance


def place_real_order(symbol: str, side: str, quantity: float, order_type: str = "MARKET",
                     price: Optional[float] = None) -> Optional[Dict[str, Any]]:
    """
    Place real order on Hyperliquid

    Args:
        symbol: Trading symbol (will be formatted for Hyperliquid)
        side: 'BUY' or 'SELL'
        quantity: Order quantity
        order_type: 'MARKET' or 'LIMIT'
        price: Limit price (required for LIMIT orders)

    Returns:
        Order result or None
    """
    trader = get_hyperliquid_trader()
    if not trader:
        logger.error("Hyperliquid trader not initialized - check private key configuration")
        return None

    # Format symbol for Hyperliquid (e.g., 'BTC' -> 'BTC/USDC:USDC')
    from services.hyperliquid_market_data import hyperliquid_client
    formatted_symbol = hyperliquid_client._format_symbol(symbol)

    if order_type == "MARKET":
        return trader.place_market_order(formatted_symbol, side, quantity)
    elif order_type == "LIMIT":
        if price is None:
            logger.error("Limit order requires price")
            return None
        return trader.place_limit_order(formatted_symbol, side, quantity, price)
    else:
        logger.error(f"Unsupported order type: {order_type}")
        return None
