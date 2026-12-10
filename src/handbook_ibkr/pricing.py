"""Price helpers: mid, tick rounding and IB's combo sign convention.

Cboe SPX/SPXW tick rules (https://www.cboe.com/tradable_products/sp_500/spx_options/specifications/):
- single leg: 0.05 below 3.00, 0.10 at or above 3.00;
- complex (multi-leg) orders: net price in 0.05 increments.

IB combo convention used here: a credit spread is sent as a BUY of the BAG at a
NEGATIVE limit price (a debit of -1.20 == a credit of 1.20).
"""

from __future__ import annotations

import math

COMBO_TICK = 0.05


def is_valid_price(x: float | None) -> bool:
    return x is not None and not math.isnan(x) and x > 0


def _valid_bid(bid: float | None) -> bool:
    # IB sends -1 for "no bid"; a 0.00 bid is legitimate for far OTM wings.
    return bid is not None and not math.isnan(bid) and bid >= 0


def mid(bid: float | None, ask: float | None) -> float | None:
    """Mid price, or None when a side is missing/NaN/-1, the ask is not positive, or crossed."""
    if not (_valid_bid(bid) and is_valid_price(ask)) or ask < bid:
        return None
    return (bid + ask) / 2.0


def spread_pct(bid: float, ask: float) -> float:
    m = mid(bid, ask)
    if m is None:
        return math.inf
    return (ask - bid) / m


def single_leg_tick(price: float) -> float:
    return 0.05 if abs(price) < 3.0 else 0.10


def round_to_tick(price: float, tick: float, mode: str = "nearest") -> float:
    """Round to a tick. mode: nearest | up | down (toward +inf / -inf)."""
    steps = price / tick
    if mode == "up":
        n = math.ceil(steps - 1e-9)
    elif mode == "down":
        n = math.floor(steps + 1e-9)
    else:
        n = math.floor(steps + 0.5)
    return round(n * tick, 2)


def round_single_leg(price: float, mode: str = "nearest") -> float:
    return round_to_tick(price, single_leg_tick(price), mode)


def round_combo(price: float, mode: str = "nearest") -> float:
    return round_to_tick(price, COMBO_TICK, mode)


# Penny-increment classes (single legs and complex orders). SPX/SPXW use the Cboe rules above.
PENNY_SYMBOLS = {"SPY", "QQQ", "IWM", "XSP"}


def combo_tick(symbol: str = "SPX") -> float:
    return 0.01 if symbol in PENNY_SYMBOLS else COMBO_TICK


def leg_tick(symbol: str, price: float) -> float:
    return 0.01 if symbol in PENNY_SYMBOLS else single_leg_tick(price)


def credit_limit_price(credit: float, symbol: str = "SPX", single_leg: bool = False) -> float:
    """Signed limit for selling a package for ``credit``: negative, on the right tick.

    Rounded toward LESS credit (we never ask for more than mid).
    """
    if credit <= 0:
        raise ValueError("credit must be positive")
    tick = leg_tick(symbol, credit) if single_leg else combo_tick(symbol)
    return -round_to_tick(credit, tick, mode="down")


def debit_limit_price(debit: float, symbol: str = "SPX", single_leg: bool = False) -> float:
    """Positive limit for buying a package for ``debit``, rounded toward paying LESS."""
    if debit <= 0:
        raise ValueError("debit must be positive")
    tick = leg_tick(symbol, debit) if single_leg else combo_tick(symbol)
    return round_to_tick(debit, tick, mode="down")


def combo_mid(legs: list[tuple[int, float | None, float | None]]) -> float | None:
    """Net mid of a combo from (signed_ratio, bid, ask) legs. +1 buy, -1 sell.

    Returns the net DEBIT (negative == credit). None if any leg has no valid quote.
    """
    total = 0.0
    for ratio, bid, ask in legs:
        m = mid(bid, ask)
        if m is None:
            return None
        total += ratio * m
    return total


def combo_natural(legs: list[tuple[int, float | None, float | None]]) -> float | None:
    """Worst-case (natural) net debit: pay the ask on buys, hit the bid on sells."""
    total = 0.0
    for ratio, bid, ask in legs:
        if mid(bid, ask) is None:
            return None
        total += ratio * (ask if ratio > 0 else bid)
    return total
