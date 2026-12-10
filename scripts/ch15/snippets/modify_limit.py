"""Revise a resting limit by sending the same orderId again. PAPER ONLY.

The pattern is: set lmtPrice, call placeOrder with that same order, then read the status. IB may
reject the revision. Error 201 means the order was already cancelled, so the replace is too late.
Error 202 cancels the revision (an unapproved modification is one case). The printout shows the
order id, the limit that was sent and the status that came back. Sending needs a ``SendPermit``.
"""

from handbook_ibkr.paper_guard import SendNotAuthorized, SendPermit, mask_account_ids

REJECT = {201, 202}


def modify_limit(ib, contract, trade, new_limit, *, permit=None):
    if not isinstance(permit, SendPermit):
        raise SendNotAuthorized("modify_limit needs a SendPermit (paper_guard.authorize_send)")
    permit.check(trade.order.account)
    requested = round(float(new_limit), 2)
    trade.order.lmtPrice = requested
    rejects = []

    def on_err(_reqId, code, msg, _contract):
        if int(code) not in REJECT:
            return
        text = mask_account_ids(str(msg).replace("\n", " "))
        rejects.append((int(code), text[:140]))

    ib.errorEvent += on_err
    try:
        updated = ib.placeOrder(contract, trade.order)
        ib.sleep(1.0)
    finally:
        ib.errorEvent -= on_err
    status = updated.orderStatus.status
    reject = ",".join(str(code) for code, _text in rejects) or "-"
    print(
        f"modify pattern orderId={updated.order.orderId} "
        f"lmt={requested} status={status} reject={reject}",
        flush=True,
    )
    for code, text in rejects:
        print(f"modify reject {code}: {text}", flush=True)
    return updated
