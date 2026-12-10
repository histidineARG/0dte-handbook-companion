"""Order construction and management for the chapter examples. PAPER ONLY.

- combos (BAG) with IB's negative-price credit convention;
- ``limit_order`` builds an order with ``transmit=False``; nothing is sent by building;
- ``place_and_wait`` sends one order, waits for a fill or times out, cancels and CONFIRMS the
  cancel. It refuses to run without a ``SendPermit`` from ``paper_guard.authorize_send``;
- ``cancel_unfilled`` cancels this client's working orders (same clientId, orderRef prefix);
- ``whatif`` asks TWS for a margin preview. In ib_async 2.2.0 ``whatIfOrder`` sends a what-if
  ``placeOrder`` request to TWS, so it needs a paper session too.

There is no helper here that sends an order to a live account.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Any

from .paper_guard import PaperSession, SendNotAuthorized, SendPermit

log = logging.getLogger(__name__)

DONE_STATES = {"Filled", "Cancelled", "ApiCancelled", "Inactive"}
WORKING_STATES = {"PendingSubmit", "ApiPending", "PreSubmitted", "Submitted", "PendingCancel"}


@dataclass(frozen=True)
class Leg:
    contract: Any  # qualified Option (conId set)
    action: str  # "BUY" or "SELL"
    ratio: int = 1


def build_combo(symbol: str, legs: list[Leg], currency: str = "USD") -> Any:
    from ib_async import Bag, ComboLeg

    combo_legs = []
    for leg in legs:
        if not leg.contract.conId:
            raise ValueError(f"leg not qualified: {leg.contract}")
        combo_legs.append(
            ComboLeg(conId=leg.contract.conId, ratio=leg.ratio, action=leg.action, exchange="SMART")
        )
    return Bag(symbol=symbol, exchange="SMART", currency=currency, comboLegs=combo_legs)


def vertical_legs(short: Any, long: Any) -> list[Leg]:
    """Credit vertical: SELL the short strike, BUY the long (further OTM) strike."""
    return [Leg(short, "SELL"), Leg(long, "BUY")]


def iron_fly_legs(short_call: Any, short_put: Any, long_call: Any, long_put: Any) -> list[Leg]:
    return [
        Leg(short_call, "SELL"),
        Leg(short_put, "SELL"),
        Leg(long_call, "BUY"),
        Leg(long_put, "BUY"),
    ]


def limit_order(
    action: str, qty: int, price: float, order_ref: str, account: str = "", tif: str = "DAY",
    transmit: bool = False,
) -> Any:
    """A limit order that is NOT transmitted unless ``transmit=True`` is passed explicitly."""
    from ib_async import LimitOrder

    o = LimitOrder(action, qty, round(price, 2), tif=tif, orderRef=order_ref, transmit=bool(transmit))
    if account:
        o.account = account
    return o


@dataclass
class FillResult:
    status: str
    filled: float
    avg_price: float | None
    trade: Any = None

    @property
    def is_filled(self) -> bool:
        return self.status == "Filled"


def wait_until(ib: Any, predicate, timeout_s: float, poll_s: float = 0.5, clock=time.monotonic):
    """Pump ib_async's event loop until predicate() or timeout. Returns predicate()."""
    deadline = clock() + timeout_s
    while not predicate():
        if clock() >= deadline:
            return predicate()
        ib.sleep(poll_s)
    return True


def place_and_wait(
    ib: Any,
    contract: Any,
    order: Any,
    fill_timeout_s: float = 120,
    cancel_confirm_timeout_s: float = 15,
    clock=time.monotonic,
    *,
    permit: SendPermit | None = None,
) -> FillResult:
    """Send one PAPER order, wait for a fill; on timeout cancel and wait until IB confirms.

    Needs ``permit`` (see ``paper_guard.authorize_send``) whose account equals ``order.account``;
    the order must carry ``transmit=True`` on purpose. ``trade.isDone()`` only *reports* state, so
    this pumps ``ib.sleep()``. A partial fill that times out is cancelled; the filled part is reported.
    """
    if not isinstance(permit, SendPermit):
        raise SendNotAuthorized("place_and_wait needs a SendPermit from paper_guard.authorize_send")
    permit.check(getattr(order, "account", ""))
    if not getattr(order, "transmit", False):
        raise SendNotAuthorized("order.transmit is False: refusing to treat a held order as sent")
    trade = ib.placeOrder(contract, order)
    wait_until(ib, lambda: trade.orderStatus.status in DONE_STATES, fill_timeout_s, clock=clock)
    status = trade.orderStatus.status
    if status not in DONE_STATES:
        log.info("order %s not filled after %ss (%s): cancelling", order.orderRef, fill_timeout_s,
                 status)
        ib.cancelOrder(order)
        confirmed = wait_until(
            ib, lambda: trade.orderStatus.status in DONE_STATES, cancel_confirm_timeout_s,
            clock=clock,
        )
        status = trade.orderStatus.status
        if not confirmed:
            log.error("cancel of %s NOT confirmed (status %s) - check TWS!", order.orderRef, status)
    filled = float(trade.orderStatus.filled or 0)
    avg = float(trade.orderStatus.avgFillPrice) if filled else None
    return FillResult(status, filled, avg, trade)


def working_trades(ib: Any, client_id: int, ref_prefix: str, account: str = "") -> list[Any]:
    """This client's working orders across the session.

    reqAllOpenOrders() returns every API client's orders, but an order can only be cancelled
    by the clientId that placed it, so we filter on our own (fixed) clientId.
    """
    trades = ib.reqAllOpenOrders()
    out = []
    for t in trades:
        o = t.order
        if o.clientId != client_id:
            continue
        if not (o.orderRef or "").startswith(ref_prefix):
            continue
        if account and o.account and o.account != account:
            continue
        if t.orderStatus.status in WORKING_STATES:
            out.append(t)
    return out


def cancel_unfilled(
    ib: Any,
    client_id: int,
    ref_prefix: str,
    account: str = "",
    confirm_timeout_s: float = 15,
) -> list[str]:
    """Cancel this client's working orders whose orderRef starts with ``ref_prefix``; confirm.

    Returns the cancelled orderRefs. Cancelling never opens risk, so no permit is needed.
    """
    cancelled = []
    targets = working_trades(ib, client_id, ref_prefix, account)
    for t in targets:
        ib.cancelOrder(t.order)
    for t in targets:
        ok = wait_until(ib, lambda t=t: t.orderStatus.status in DONE_STATES, confirm_timeout_s)
        if ok:
            cancelled.append(t.order.orderRef)
        else:
            log.error("cancel not confirmed for %s", t.order.orderRef)
    return cancelled


def whatif(session: PaperSession, contract: Any, order: Any) -> Any:
    """Margin preview from TWS. Requires a verified paper session (see module docstring).

    With ib_async 2.2.0 this sends a what-if request to TWS; it does not create a working order.
    """
    if not isinstance(session, PaperSession):
        raise SendNotAuthorized("whatif needs a PaperSession from paper_guard.connect_paper")
    return session.ib.whatIfOrder(contract, order)


def make_order_ref(prefix: str, strategy: str, day_yyyymmdd: str, seq: int) -> str:
    return f"{prefix}-{strategy}-{day_yyyymmdd}-{seq:03d}"
