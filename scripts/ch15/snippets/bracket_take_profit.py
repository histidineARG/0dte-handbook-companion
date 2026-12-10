"""Bracket: parent limit buy, take-profit limit sell, stop-loss child. PAPER ONLY.

``build_bracket`` only builds the three linked orders (nothing is sent). The transmit chain is the
usual one: parent False, take-profit False, and the stop, the LAST child, True, so TWS releases the
whole group when the last order arrives. The two children share an OCA group. ``place_bracket``
sends the group and needs a ``SendPermit``.
"""

from ib_async import LimitOrder, StopOrder

from handbook_ibkr.paper_guard import SendNotAuthorized, SendPermit


def build_bracket(account, entry, take_profit, stop, order_ids, order_ref="ch15-bracket"):
    """Return ``[parent, take_profit, stop]``; ``order_ids`` are three caller-supplied order ids."""
    parent_id, tp_id, sl_id = (int(i) for i in order_ids)
    parent = LimitOrder("BUY", 1, round(entry, 2), tif="DAY", orderRef=order_ref)
    parent.orderId = parent_id
    tp = LimitOrder("SELL", 1, round(take_profit, 2), tif="DAY", orderRef=order_ref)
    tp.orderId, tp.parentId = tp_id, parent_id
    sl = StopOrder("SELL", 1, round(stop, 2), tif="DAY", orderRef=order_ref)
    sl.orderId, sl.parentId = sl_id, parent_id
    for order in (tp, sl):
        order.ocaGroup, order.ocaType = f"{order_ref}-oca", 1
    for order in (parent, tp, sl):
        order.account = account
    parent.transmit, tp.transmit, sl.transmit = False, False, True
    return [parent, tp, sl]


def place_bracket(ib, contract, account, entry, take_profit, stop, order_ref="ch15-bracket", *,
                  permit=None):
    if not isinstance(permit, SendPermit):
        raise SendNotAuthorized("place_bracket needs a SendPermit (paper_guard.authorize_send)")
    permit.check(account)
    order_ids = [ib.client.getReqId() for _ in range(3)]  # what ib.bracketOrder() does internally
    bracket = build_bracket(account, entry, take_profit, stop, order_ids, order_ref)
    trades = [ib.placeOrder(contract, order) for order in bracket]
    ib.sleep(1.5)
    return trades
