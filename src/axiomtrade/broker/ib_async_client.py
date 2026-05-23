from __future__ import annotations

from contextlib import suppress
from datetime import UTC, datetime
from decimal import Decimal

from axiomtrade.broker.contracts import BrokerClient
from axiomtrade.config import BrokerConnectionConfig
from axiomtrade.domain.models import (
    AccountSnapshot,
    BrokerStateSnapshot,
    ExecutionFill,
    OpenOrderSnapshot,
    PositionSnapshot,
)


def _decimal(value: object) -> Decimal:
    if value in (None, ""):
        return Decimal("0")
    return Decimal(str(value))


def _maybe_decimal(value: object) -> Decimal | None:
    if value in (None, ""):
        return None
    return Decimal(str(value))


class IbAsyncBrokerClient(BrokerClient):
    def __init__(self, config: BrokerConnectionConfig) -> None:
        self.config = config

    def fetch_state(self) -> BrokerStateSnapshot:
        try:
            from ib_async import IB
        except ImportError as exc:
            raise RuntimeError(
                "ib_async is not installed. Run `uv sync` before fetching broker state."
            ) from exc

        ib = IB()
        captured_at = datetime.now(UTC)
        try:
            ib.connect(
                self.config.host,
                self.config.port,
                clientId=self.config.client_id,
                timeout=self.config.timeout_seconds,
                readonly=self.config.readonly,
            )
            account_id = self._resolve_account_id(ib)
            account = self._fetch_account_snapshot(ib, captured_at, account_id)
            positions = self._fetch_positions(ib, captured_at, account_id)
            open_orders = self._fetch_open_orders(ib, captured_at, account_id)
            executions = self._fetch_executions(ib, captured_at, account_id)
            return BrokerStateSnapshot(
                captured_at=captured_at,
                account=account,
                positions=positions,
                open_orders=open_orders,
                executions=executions,
            )
        finally:
            with suppress(Exception):
                ib.disconnect()

    def _resolve_account_id(self, ib: object) -> str:
        if self.config.account:
            return self.config.account

        accounts = ib.managedAccounts()
        if not accounts:
            raise RuntimeError("No IBKR accounts were returned by ib_async.")
        if len(accounts) > 1:
            raise RuntimeError(
                "Multiple IBKR accounts detected. Specify one with `--account` or `IB_ACCOUNT`."
            )
        return accounts[0]

    def _fetch_account_snapshot(
        self,
        ib: object,
        captured_at: datetime,
        account_id: str,
    ) -> AccountSnapshot:
        summary_items = ib.accountSummary(account_id)
        values = {item.tag: item.value for item in summary_items if item.account == account_id}

        return AccountSnapshot(
            captured_at=captured_at,
            account_id=account_id,
            net_liquidation=_decimal(values.get("NetLiquidation")),
            cash=_decimal(values.get("TotalCashValue")),
            buying_power=_decimal(values.get("BuyingPower")),
            equity_with_loan_value=_decimal(values.get("EquityWithLoanValue")),
        )

    def _fetch_positions(
        self,
        ib: object,
        captured_at: datetime,
        account_id: str,
    ) -> list[PositionSnapshot]:
        portfolio_items = ib.portfolio(account_id)
        return [
            PositionSnapshot(
                captured_at=captured_at,
                account_id=item.account,
                symbol=item.contract.symbol or item.contract.localSymbol,
                quantity=_decimal(item.position),
                market_price=_decimal(item.marketPrice),
                market_value=_decimal(item.marketValue),
                average_cost=_decimal(item.averageCost),
                unrealized_pnl=_decimal(item.unrealizedPNL),
                realized_pnl=_decimal(item.realizedPNL),
            )
            for item in portfolio_items
        ]

    def _fetch_open_orders(
        self,
        ib: object,
        captured_at: datetime,
        account_id: str,
    ) -> list[OpenOrderSnapshot]:
        open_trades = ib.openTrades()
        snapshots: list[OpenOrderSnapshot] = []
        for trade in open_trades:
            order_account = trade.order.account or account_id
            if order_account != account_id:
                continue
            snapshots.append(
                OpenOrderSnapshot(
                    captured_at=captured_at,
                    account_id=order_account,
                    order_id=str(trade.order.orderId),
                    symbol=trade.contract.symbol or trade.contract.localSymbol,
                    side=trade.order.action,
                    order_type=trade.order.orderType,
                    quantity=_decimal(trade.order.totalQuantity),
                    limit_price=_maybe_decimal(trade.order.lmtPrice),
                    stop_price=_maybe_decimal(trade.order.auxPrice),
                    status=trade.orderStatus.status,
                )
            )
        return snapshots

    def _fetch_executions(
        self,
        ib: object,
        captured_at: datetime,
        account_id: str,
    ) -> list[ExecutionFill]:
        fills = ib.reqExecutions()
        snapshots: list[ExecutionFill] = []
        for fill in fills:
            execution = fill.execution
            if execution.acctNumber != account_id:
                continue
            snapshots.append(
                ExecutionFill(
                    captured_at=captured_at,
                    account_id=execution.acctNumber,
                    execution_id=execution.execId,
                    order_id=str(execution.orderId),
                    symbol=fill.contract.symbol or fill.contract.localSymbol,
                    side=execution.side,
                    quantity=_decimal(execution.shares),
                    price=_decimal(execution.price),
                    executed_at=execution.time,
                )
            )
        return snapshots
