"""Market data snapshots with sanity checks.

Strategies refuse to price an order unless every leg has a sane two-sided quote.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from .pricing import mid, spread_pct

DELAYED_TYPES = {3, 4}


@dataclass(frozen=True)
class Quote:
    bid: float | None
    ask: float | None
    last: float | None = None
    delta: float | None = None
    iv: float | None = None
    gamma: float | None = None
    theta: float | None = None  # per day, per unit of underlying (IB model greeks)
    vega: float | None = None

    @property
    def mid(self) -> float | None:
        return mid(self.bid, self.ask)


class BadQuote(ValueError):
    pass


def _num(x: Any) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(v) else v


def quote_from_ticker(t: Any) -> Quote:
    greeks = getattr(t, "modelGreeks", None)  # None until greeks arrive / without subscription
    return Quote(
        bid=_num(getattr(t, "bid", None)),
        ask=_num(getattr(t, "ask", None)),
        last=_num(getattr(t, "last", None)),
        delta=_num(getattr(greeks, "delta", None)) if greeks else None,
        iv=_num(getattr(greeks, "impliedVol", None)) if greeks else None,
        gamma=_num(getattr(greeks, "gamma", None)) if greeks else None,
        theta=_num(getattr(greeks, "theta", None)) if greeks else None,
        vega=_num(getattr(greeks, "vega", None)) if greeks else None,
    )


def check_quote(q: Quote, max_spread_pct: float) -> None:
    """Raise BadQuote for missing, crossed or too-wide quotes."""
    if q.mid is None:
        raise BadQuote(f"no valid two-sided quote (bid={q.bid}, ask={q.ask})")
    if q.mid >= 0.20 and spread_pct(q.bid, q.ask) > max_spread_pct:  # cheap wings are exempt
        raise BadQuote(f"spread too wide: bid={q.bid} ask={q.ask}")


def snapshot(ib: Any, contracts: list[Any]) -> list[Quote]:
    """One-shot quotes via reqTickers (it cancels the streaming lines itself)."""
    tickers = ib.reqTickers(*contracts)
    return [quote_from_ticker(t) for t in tickers]


def index_price(ib: Any, index_contract: Any) -> float:
    (t,) = ib.reqTickers(index_contract)
    for attr in ("last", "close"):
        v = _num(getattr(t, attr, None))
        if v and v > 0:
            return v
    mp = _num(t.marketPrice()) if hasattr(t, "marketPrice") else None
    if mp and mp > 0:
        return mp
    raise BadQuote("no index price: check the Cboe index market data subscription (error 354)")


def require_live_data(market_data_type: int) -> None:
    if market_data_type in DELAYED_TYPES:
        raise BadQuote("delayed market data configured; strategies will not trade on it")
