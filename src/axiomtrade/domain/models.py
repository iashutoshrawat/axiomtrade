from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal


@dataclass(slots=True)
class AccountSnapshot:
    captured_at: datetime
    account_id: str
    net_liquidation: Decimal
    cash: Decimal
    buying_power: Decimal
    equity_with_loan_value: Decimal


@dataclass(slots=True)
class PositionSnapshot:
    captured_at: datetime
    account_id: str
    symbol: str
    quantity: Decimal
    market_price: Decimal
    market_value: Decimal
    average_cost: Decimal
    unrealized_pnl: Decimal
    realized_pnl: Decimal = Decimal("0")


@dataclass(slots=True)
class OpenOrderSnapshot:
    captured_at: datetime
    account_id: str
    order_id: str
    symbol: str
    side: str
    order_type: str
    quantity: Decimal
    limit_price: Decimal | None = None
    stop_price: Decimal | None = None
    status: str = "UNKNOWN"


@dataclass(slots=True)
class ExecutionFill:
    captured_at: datetime
    account_id: str
    execution_id: str
    order_id: str
    symbol: str
    side: str
    quantity: Decimal
    price: Decimal
    executed_at: datetime


@dataclass(slots=True)
class BrokerStateSnapshot:
    captured_at: datetime
    account: AccountSnapshot
    positions: list[PositionSnapshot] = field(default_factory=list)
    open_orders: list[OpenOrderSnapshot] = field(default_factory=list)
    executions: list[ExecutionFill] = field(default_factory=list)
