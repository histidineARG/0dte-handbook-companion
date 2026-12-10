"""Take-profit sell for a position that has already filled. PAPER ONLY.

The child uses parentId and an OCA group so it attaches to that existing fill. By default this
only builds and prints the order: ``transmit=False`` means nothing is sent. Passing
``transmit=True`` sends it and needs a ``SendPermit`` (``paper_guard.authorize_send``).
"""

from ib_async import LimitOrder

from handbook_ibkr.paper_guard import SendNotAuthorized, SendPermit


def attach_take_profit(
    ib, contract, account, parent_order_id, qty, limit_px,
    order_ref="ch15-tp", transmit=False, *, permit=None,
):
    order = LimitOrder("SELL", int(qty), round(float(limit_px), 2), tif="DAY", orderRef=order_ref)
    order.account = account
    order.parentId = int(parent_order_id)
    order.ocaGroup = f"{order_ref}-oca"
    order.ocaType = 1
    order.transmit = bool(transmit)
    print(
        f"take-profit setup action={order.action} qty={order.totalQuantity} "
        f"lmt={order.lmtPrice} parentId={order.parentId} "
        f"oca={order.ocaGroup} transmit={order.transmit}",
        flush=True,
    )
    if not order.transmit:
        return order
    if not isinstance(permit, SendPermit):
        raise SendNotAuthorized("sending needs a SendPermit (paper_guard.authorize_send)")
    permit.check(account)
    trade = ib.placeOrder(contract, order)
    ib.sleep(1.0)
    return trade
