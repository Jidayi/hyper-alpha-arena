"""
Real Trading Executor with Safety Checks
Decides whether to do paper trading or real trading
"""
import logging
from typing import Optional, Dict, Any
from decimal import Decimal
from sqlalchemy.orm import Session
from database.models import Order, Account
from services.hyperliquid_trading import place_real_order, get_hyperliquid_trader

logger = logging.getLogger(__name__)


class TradingSafetyCheck:
    """Safety checks before executing real trades"""

    @staticmethod
    def check_daily_trade_limit(db: Session, account: Account) -> tuple[bool, str]:
        """Check if account hasn't exceeded daily trade limit"""
        from datetime import datetime, timedelta
        from database.models import Order

        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

        today_orders = db.query(Order).filter(
            Order.account_id == account.id,
            Order.created_at >= today_start,
            Order.status.in_(["FILLED", "PENDING"])
        ).count()

        daily_limit = getattr(account, 'daily_trade_limit', 100)

        if today_orders >= daily_limit:
            return False, f"Daily trade limit reached ({today_orders}/{daily_limit})"

        return True, "OK"

    @staticmethod
    def check_daily_loss_limit(db: Session, account: Account) -> tuple[bool, str]:
        """Check if account hasn't exceeded daily loss limit"""
        from datetime import datetime
        from database.models import Trade

        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

        # Calculate today's P&L
        today_trades = db.query(Trade).filter(
            Trade.account_id == account.id,
            Trade.trade_time >= today_start
        ).all()

        total_pnl = 0
        for trade in today_trades:
            if trade.side == "BUY":
                total_pnl -= float(trade.price * trade.quantity + trade.commission)
            else:
                total_pnl += float(trade.price * trade.quantity - trade.commission)

        daily_loss_limit = float(getattr(account, 'daily_loss_limit', 1000))

        if total_pnl < -daily_loss_limit:
            return False, f"Daily loss limit exceeded (${abs(total_pnl):.2f})"

        return True, f"P&L today: ${total_pnl:.2f}"

    @staticmethod
    def check_position_size(account: Account, order_value: float) -> tuple[bool, str]:
        """Check if single position isn't too large"""
        MAX_POSITION_PERCENT = 0.30  # Max 30% of capital per position

        total_capital = float(account.initial_capital)
        max_position = total_capital * MAX_POSITION_PERCENT

        if order_value > max_position:
            return False, f"Position too large (${order_value:.2f} > ${max_position:.2f} max)"

        return True, "OK"

    @staticmethod
    def run_all_checks(db: Session, account: Account, order_value: float) -> tuple[bool, str]:
        """Run all safety checks"""
        checks = [
            TradingSafetyCheck.check_daily_trade_limit(db, account),
            TradingSafetyCheck.check_daily_loss_limit(db, account),
            TradingSafetyCheck.check_position_size(account, order_value),
        ]

        for passed, message in checks:
            if not passed:
                return False, message
            logger.info(f"Safety check: {message}")

        return True, "All safety checks passed"


def execute_order_with_mode(db: Session, order: Order, account: Account,
                             execution_price: Decimal) -> tuple[bool, Optional[str]]:
    """
    Execute order based on trading mode (paper or real)

    Args:
        db: Database session
        order: Order to execute
        account: Account object
        execution_price: Price to execute at

    Returns:
        (success: bool, exchange_order_id: Optional[str])
    """
    # Check trading mode
    trading_mode = getattr(account, 'trading_mode', 'paper')

    if trading_mode == 'paper':
        # Paper trading - just update database (existing behavior)
        logger.info(f"PAPER TRADING: Order {order.order_no}")
        from services.order_matching import _execute_order
        success = _execute_order(db, order, account, execution_price)
        return success, None

    elif trading_mode == 'real':
        # Real trading - send to exchange
        logger.info(f"REAL TRADING: Order {order.order_no}")

        # Safety checks first
        order_value = float(execution_price * Decimal(str(order.quantity)))
        passed, message = TradingSafetyCheck.run_all_checks(db, account, order_value)

        if not passed:
            logger.warning(f"Safety check failed: {message}")
            order.status = "REJECTED"
            db.commit()
            return False, None

        # Get Hyperliquid trader
        private_key = getattr(account, 'hyperliquid_private_key', None)
        use_testnet = getattr(account, 'use_testnet', 'true') == 'true'

        if not private_key or private_key in ["", "your-private-key-here"]:
            logger.error("No private key configured for real trading")
            order.status = "REJECTED"
            db.commit()
            return False, None

        # Initialize trader with account's private key
        from services.hyperliquid_trading import HyperliquidTrader
        try:
            trader = HyperliquidTrader(private_key, testnet=use_testnet)
        except Exception as e:
            logger.error(f"Failed to initialize trader: {e}")
            order.status = "REJECTED"
            db.commit()
            return False, None

        # Place real order
        try:
            # Format symbol for Hyperliquid
            from services.hyperliquid_market_data import hyperliquid_client
            formatted_symbol = hyperliquid_client._format_symbol(order.symbol)

            # Place order on exchange
            if order.order_type == "MARKET":
                result = trader.place_market_order(
                    formatted_symbol,
                    order.side,
                    float(order.quantity)
                )
            else:  # LIMIT
                result = trader.place_limit_order(
                    formatted_symbol,
                    order.side,
                    float(order.quantity),
                    float(order.price) if order.price else float(execution_price)
                )

            if result:
                # Success - update database to match
                logger.info(f"✅ Real order executed: {result.get('id')}")
                from services.order_matching import _execute_order
                success = _execute_order(db, order, account, execution_price)
                return success, result.get('id')
            else:
                logger.error("Exchange returned no result")
                order.status = "FAILED"
                db.commit()
                return False, None

        except Exception as e:
            logger.error(f"Failed to execute real order: {e}")
            order.status = "FAILED"
            db.commit()
            return False, None

    else:
        logger.error(f"Unknown trading mode: {trading_mode}")
        return False, None


def check_and_execute_order_with_mode(db: Session, order: Order) -> bool:
    """
    Wrapper for check_and_execute_order that supports real trading

    This replaces the existing check_and_execute_order function
    """
    if order.status != "PENDING":
        return False

    try:
        from services.market_data import get_last_price

        # Get current market price
        current_price = get_last_price(order.symbol, order.market)
        current_price_decimal = Decimal(str(current_price))

        # Get account
        account = db.query(Account).filter(Account.id == order.account_id).first()
        if not account:
            logger.error(f"Account not found for order {order.order_no}")
            return False

        # Check execution conditions
        should_execute = False
        execution_price = current_price_decimal

        if order.order_type == "MARKET":
            should_execute = True
            execution_price = current_price_decimal
        elif order.order_type == "LIMIT":
            limit_price = Decimal(str(order.price))
            if order.side == "BUY" and limit_price >= current_price_decimal:
                should_execute = True
                execution_price = current_price_decimal
            elif order.side == "SELL" and limit_price <= current_price_decimal:
                should_execute = True
                execution_price = current_price_decimal

        if not should_execute:
            return False

        # Execute with trading mode awareness
        success, exchange_order_id = execute_order_with_mode(db, order, account, execution_price)

        if success and exchange_order_id:
            logger.info(f"Exchange order ID: {exchange_order_id}")

        return success

    except Exception as e:
        logger.error(f"Error executing order {order.order_no}: {e}")
        return False
