"""Delayed price for the paper demo when live quotes are not shared.

If live market-data subscriptions are not shared with the paper login, a type-1
request does not return a bid or ask. Fall back to delayed data:

    ib.reqMarketDataType(3)  # 15-minute delayed, before reqMktData

Tick types 66/67/68 are delayed bid/ask/last. Those ticks
can be empty (10090, and 10197 while a live session is competing).
The price source is then the latest 1-minute historical BID_ASK bar.
That bar is delayed too: open is the bid, close is the ask.
"""

from __future__ import annotations


def _px(value):
    if isinstance(value, (int, float)) and value == value and 0 < value < 1e8:
        return float(value)
    return None


def delayed_bid_ask(ib, contract, wait_s: float = 8):
    """Return bid/ask/last tagged with the delayed source that produced them."""
    # Delayed (type 3) before the request. Type 1 is live and is not shared.
    ib.reqMarketDataType(3)
    ticker = ib.reqMktData(contract, "", False, False)
    ib.sleep(wait_s)
    bid = _px(ticker.bid)
    ask = _px(ticker.ask)
    last = _px(ticker.last)
    mdt = ticker.marketDataType
    ib.cancelMktData(contract)

    bar_time = None
    source = "delayed-stream"
    if bid is None and ask is None and last is None:
        source = "delayed-historical-bid-ask"
        bars = ib.reqHistoricalData(
            contract,
            endDateTime="",
            durationStr="1800 S",
            barSizeSetting="1 min",
            whatToShow="BID_ASK",
            useRTH=True,
            formatDate=1,
            timeout=25,
        )
        if bars:
            bid = _px(bars[-1].open)
            ask = _px(bars[-1].close)
            bar_time = str(bars[-1].date)
        else:
            source = "none"
        if last is None:
            trades = ib.reqHistoricalData(
                contract,
                endDateTime="",
                durationStr="1800 S",
                barSizeSetting="1 min",
                whatToShow="TRADES",
                useRTH=True,
                formatDate=1,
                timeout=25,
            )
            if trades:
                last = _px(trades[-1].close)
                bar_time = bar_time or str(trades[-1].date)
    return {
        "source": source,
        "marketDataType": mdt,
        "bid": bid,
        "ask": ask,
        "last": last,
        "bar": bar_time,
    }
