"""Shared fixtures. ``no_network`` blocks sockets and IB construction for the chapter-script tests."""

import socket
from types import SimpleNamespace

import pytest


@pytest.fixture
def no_network(monkeypatch):
    import ib_async

    def forbidden(*args, **kwargs):
        raise RuntimeError("Network and IB construction are blocked in these tests")

    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.setattr(socket, "create_connection", forbidden)
    monkeypatch.setattr(ib_async.IB, "__init__", forbidden)


class _Event:
    def __init__(self):
        self.handlers = []

    def __iadd__(self, handler):
        self.handlers.append(handler)
        return self

    def __isub__(self, handler):
        self.handlers.remove(handler)
        return self


class FakeIB:
    """Minimal stand-in for ib_async.IB that records orders and never touches a network."""

    def __init__(self, accounts=("DUTEST001",), status="Submitted"):
        self.accounts = list(accounts)
        self.status = status
        self.placed = []
        self.cancelled = []
        self.errorEvent = _Event()
        self._id = 100
        self.client = SimpleNamespace(getReqId=self._next_id)

    def _next_id(self):
        self._id += 1
        return self._id

    def managedAccounts(self):
        return self.accounts

    def sleep(self, _seconds):
        return True

    def placeOrder(self, contract, order):
        if not getattr(order, "orderId", 0):
            order.orderId = self._next_id()
        for existing in self.placed:  # sending the same order id again is a modify, not a new order
            if existing.order.orderId == order.orderId:
                existing.order = order
                return existing
        trade = SimpleNamespace(contract=contract, order=order,
                                orderStatus=SimpleNamespace(status=self.status, filled=0, avgFillPrice=0.0),
                                fills=[])
        self.placed.append(trade)
        return trade

    def cancelOrder(self, order):
        self.cancelled.append(order)
        for t in self.placed:
            if t.order is order:
                t.orderStatus.status = "Cancelled"

    def reqAllOpenOrders(self):
        return [t for t in self.placed if t.orderStatus.status not in {"Cancelled", "Filled"}]

    def openTrades(self):
        return self.reqAllOpenOrders()

    def positions(self, account=""):
        return []

    def whatIfOrder(self, contract, order):
        return SimpleNamespace(initMarginChange="0", commission=0.0, warningText="")

    def disconnect(self):
        pass
