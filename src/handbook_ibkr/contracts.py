"""Contracts: SPX index, SPXW 0DTE options, option chains.

SPX has two trading classes on Cboe:
- ``SPX``  : AM-settled standard monthlies (3rd Friday);
- ``SPXW`` : PM-settled weeklies/dailies, which is what "SPX 0DTE" means.
Always set ``tradingClass='SPXW'`` or qualification can be ambiguous (error 200).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any


def spx_index() -> Any:
    from ib_async import Index

    return Index("SPX", "CBOE", "USD")


def spxw_option(expiry: str, strike: float, right: str) -> Any:
    """One SPXW option. expiry is YYYYMMDD (ET date), right is 'C' or 'P'."""
    from ib_async import Option

    right = right.upper()
    if right not in ("C", "P"):
        raise ValueError("right must be 'C' or 'P'")
    return Option(
        symbol="SPX",
        lastTradeDateOrContractMonth=expiry,
        strike=float(strike),
        right=right,
        exchange="SMART",
        multiplier="100",
        currency="USD",
        tradingClass="SPXW",
    )


@dataclass(frozen=True)
class Chain:
    trading_class: str
    exchange: str
    expirations: frozenset[str]
    strikes: tuple[float, ...]


def select_chain(chains: list[Any], trading_class: str = "SPXW", exchange: str = "SMART") -> Chain:
    """Pick the chain for ``trading_class``/``exchange`` from reqSecDefOptParams output.

    reqSecDefOptParams returns several chains (one per exchange x trading class) in no
    guaranteed order, so never take chains[0].
    """
    for ch in chains:
        if ch.tradingClass == trading_class and ch.exchange == exchange:
            return Chain(
                ch.tradingClass, ch.exchange, frozenset(ch.expirations), tuple(sorted(ch.strikes))
            )
    available = sorted({(c.tradingClass, c.exchange) for c in chains})
    raise LookupError(f"no {trading_class}@{exchange} chain; got {available}")


def spxw_chain(ib: Any, index_contract: Any | None = None) -> Chain:
    idx = index_contract or spx_index()
    if not getattr(idx, "conId", 0):
        ib.qualifyContracts(idx)
    chains = ib.reqSecDefOptParams(idx.symbol, "", idx.secType, idx.conId)
    return select_chain(chains, "SPXW", "SMART")


def require_0dte(chain: Chain, expiry: str) -> None:
    if expiry not in chain.expirations:
        raise LookupError(f"no SPXW expiry {expiry} listed (holiday, or chain not loaded?)")


def round_strike(price: float, step: float = 5, direction: str = "nearest") -> float:
    """Round an index level to the strike grid."""
    x = price / step
    if direction == "down":
        n = math.floor(x)
    elif direction == "up":
        n = math.ceil(x)
    else:
        n = math.floor(x + 0.5)
    return float(n * step)


def strikes_near(chain: Chain, center: float, width: float) -> list[float]:
    return [k for k in chain.strikes if abs(k - center) <= width]


def qualify_all(ib: Any, contracts: list[Any], cache: dict | None = None) -> list[Any]:
    """Qualify in ONE call (pacing friendly) and cache conIds by (expiry, strike, right)."""
    cache = {} if cache is None else cache
    todo = []
    for c in contracts:
        key = (c.lastTradeDateOrContractMonth, c.strike, c.right, c.tradingClass)
        if key in cache:
            c.conId = cache[key]
        else:
            todo.append(c)
    if todo:
        ib.qualifyContracts(*todo)
        for c in todo:
            if not c.conId:
                raise LookupError(f"could not qualify {c}")
            cache[(c.lastTradeDateOrContractMonth, c.strike, c.right, c.tradingClass)] = c.conId
    return contracts


# --- generic underlyings (SPX/XSP index options, SPY/QQQ/IWM ETF options) ---------------------

INDEX_SYMBOLS = {"SPX": "CBOE", "XSP": "CBOE", "NDX": "NASDAQ", "VIX": "CBOE", "VIX1D": "CBOE"}
# Trading class to use for daily/weekly expirations. SPX dailies are SPXW; ETFs use their symbol.
TRADING_CLASS = {"SPX": "SPXW", "XSP": "XSP", "NDX": "NDXP", "SPY": "SPY", "QQQ": "QQQ", "IWM": "IWM"}
STRIKE_STEP = {"SPX": 5.0, "XSP": 1.0, "SPY": 1.0, "QQQ": 1.0, "IWM": 1.0, "NDX": 10.0}


def underlying(symbol: str) -> Any:
    """Index for SPX/XSP/NDX/VIX, Stock (SMART) otherwise."""
    from ib_async import Index, Stock

    if symbol in INDEX_SYMBOLS:
        return Index(symbol, INDEX_SYMBOLS[symbol], "USD")
    return Stock(symbol, "SMART", "USD")


def option(symbol: str, expiry: str, strike: float, right: str) -> Any:
    """Option on any supported underlying with the right trading class."""
    if symbol == "SPX":
        return spxw_option(expiry, strike, right)
    from ib_async import Option

    right = right.upper()
    if right not in ("C", "P"):
        raise ValueError("right must be 'C' or 'P'")
    return Option(symbol=symbol, lastTradeDateOrContractMonth=expiry, strike=float(strike),
                  right=right, exchange="SMART", multiplier="100", currency="USD",
                  tradingClass=TRADING_CLASS.get(symbol, symbol))


def option_chain(ib: Any, symbol: str, und: Any | None = None) -> Chain:
    und = und or underlying(symbol)
    if not getattr(und, "conId", 0):
        ib.qualifyContracts(und)
    chains = ib.reqSecDefOptParams(und.symbol, "", und.secType, und.conId)
    return select_chain(chains, TRADING_CLASS.get(symbol, symbol), "SMART")


def pick_expiry(chain: Chain, today: str, days_out: int = 0) -> str:
    """First listed expiry at least ``days_out`` calendar days after ``today`` (YYYYMMDD).

    days_out=0 -> today's (0DTE) expiry, which must be listed.
    """
    from datetime import datetime, timedelta

    if days_out == 0:
        require_0dte(chain, today)
        return today
    target = (datetime.strptime(today, "%Y%m%d") + timedelta(days=days_out)).strftime("%Y%m%d")
    later = sorted(e for e in chain.expirations if e >= target)
    if not later:
        raise LookupError(f"no expiry on or after {target}")
    return later[0]


def nearest_listed(strikes: tuple[float, ...] | list[float], target: float, side: str = "nearest"):
    """Listed strike nearest to target; side='above' (>=) or 'below' (<=)."""
    if side == "above":
        cands = [k for k in strikes if k >= target]
        return min(cands) if cands else None
    if side == "below":
        cands = [k for k in strikes if k <= target]
        return max(cands) if cands else None
    return min(strikes, key=lambda k: (abs(k - target), k)) if strikes else None
