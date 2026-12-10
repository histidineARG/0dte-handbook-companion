"""Cancel one resting order and wait until TWS reports it done."""

DONE = {"Filled", "Cancelled", "ApiCancelled", "Inactive"}


def cancel_order(ib, trade, timeout_s=15):
    ib.cancelOrder(trade.order)
    for _ in range(int(timeout_s / 0.5)):
        ib.sleep(0.5)
        if trade.orderStatus.status in DONE:
            break
    return trade.orderStatus.status
