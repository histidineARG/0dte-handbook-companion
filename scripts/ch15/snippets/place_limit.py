"""Place a 1-lot limit buy that should rest (priced below the market). PAPER ONLY.

``build_resting_buy`` only builds the order (``transmit=False``). ``place_resting_buy`` sends it and
therefore needs a ``SendPermit`` from ``handbook_ibkr.paper_guard.authorize_send``.
"""

from ib_async import LimitOrder

from handbook_ibkr.paper_guard import SendNotAuthorized, SendPermit


def build_resting_buy(account, limit_px, order_ref="ch15-rest", transmit=False):
    order = LimitOrder("BUY", 1, round(limit_px, 2), tif="DAY", orderRef=order_ref)
    order.account = account
    order.transmit = bool(transmit)
    return order


def place_resting_buy(ib, contract, account, limit_px, order_ref="ch15-rest", *, permit=None):
    if not isinstance(permit, SendPermit):
        raise SendNotAuthorized("place_resting_buy needs a SendPermit (paper_guard.authorize_send)")
    permit.check(account)
    order = build_resting_buy(account, limit_px, order_ref, transmit=True)
    trade = ib.placeOrder(contract, order)
    ib.sleep(1.0)
    return trade
