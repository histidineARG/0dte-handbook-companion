"""Chapter 16 helpers: an AI assistant writes the code, the trader owns every order.

Pure functions (testable offline) plus thin wrappers over ib_async calls shared by the Chapter 16
notebooks and ``scripts/ch16/preclose_risk_check.py``.

Guardrails encoded here or in ``handbook_ibkr.paper_guard``:

- ``require_paper_account``: refuse anything that is not a paper account (``DU...`` or ``DF...``).
  The port number proves nothing: TWS paper and live can both be set to listen on 7497.
- ``confirm_send``: a typed confirmation phrase before any order leaves the process.
- ``zero_dte_expiry``: the 0DTE expiry is the *New York* date, never the machine's local date.

All parameters used with these helpers are illustrative examples, not the author's settings.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from .clock import to_et
from .paper_guard import (  # noqa: F401  (re-exported: the book's listings import them from here)
    CONFIRM_PHRASE,
    NotPaperAccount,
    confirm_send,
    mask_account,
    require_paper_account,
)

masked = mask_account


class ContractSpecError(ValueError):
    pass


# --- time ---------------------------------------------------------------------------------------


def zero_dte_expiry(ts: datetime) -> str:
    """The 0DTE expiry (YYYYMMDD) for ``ts``: the America/New_York date.

    A naive datetime raises: "now" on a laptop in Chicago or Shanghai is not the market's date.
    """
    return to_et(ts).strftime("%Y%m%d")


# --- contract checks ----------------------------------------------------------------------------


def check_spxw_option(contract: Any, expected_expiry: str | None = None) -> None:
    """Catch the common AI mistakes on SPX options before anything is requested."""
    if getattr(contract, "secType", "OPT") != "OPT":
        raise ContractSpecError(f"expected an option, got secType {contract.secType!r}")
    if contract.symbol != "SPX":
        raise ContractSpecError(f"symbol must be 'SPX' (got {contract.symbol!r}); SPXW is the class")
    if contract.tradingClass != "SPXW":
        raise ContractSpecError(
            f"tradingClass must be 'SPXW' for daily PM-settled expiries (got {contract.tradingClass!r})"
        )
    if str(contract.multiplier) != "100":
        raise ContractSpecError(f"SPX option multiplier is 100 (got {contract.multiplier!r})")
    if expected_expiry and contract.lastTradeDateOrContractMonth != expected_expiry:
        raise ContractSpecError(
            f"expiry {contract.lastTradeDateOrContractMonth} is not the expected {expected_expiry}"
        )


def chunked(seq: Sequence[Any], size: int) -> list[list[Any]]:
    """Split requests into batches (market-data lines and pacing limits)."""
    if size <= 0:
        raise ValueError("size must be positive")
    return [list(seq[i:i + size]) for i in range(0, len(seq), size)]


# --- chain rows and strike selection ------------------------------------------------------------


@dataclass(frozen=True)
class ChainRow:
    strike: float
    right: str  # "C" or "P"
    bid: float | None
    ask: float | None
    delta: float | None
    iv: float | None

    @property
    def mid(self) -> float | None:
        if self.bid is None or self.ask is None or self.bid < 0 or self.ask < self.bid:
            return None
        return (self.bid + self.ask) / 2


def pick_by_delta(rows: Iterable[ChainRow], right: str, target: float,
                  max_miss: float = 0.03) -> ChainRow:
    """Row of ``right`` whose |delta| is closest to ``target``; raise if none within ``max_miss``."""
    cands = [r for r in rows if r.right == right and r.delta is not None and not math.isnan(r.delta)]
    if not cands:
        raise LookupError(f"no {right} rows with a delta (greeks missing? market data?)")
    best = min(cands, key=lambda r: (abs(abs(r.delta) - target), r.strike))
    if abs(abs(best.delta) - target) > max_miss:
        raise LookupError(f"closest {right} delta {best.delta:.3f} misses target {target} by > {max_miss}")
    return best


@dataclass(frozen=True)
class CondorStrikes:
    long_put: float
    short_put: float
    short_call: float
    long_call: float

    @property
    def put_width(self) -> float:
        return self.short_put - self.long_put

    @property
    def call_width(self) -> float:
        return self.long_call - self.short_call


def iron_condor_strikes(rows: Sequence[ChainRow], listed: Sequence[float], short_delta: float,
                        wing_width: float, max_miss: float = 0.03) -> CondorStrikes:
    """Short strikes by delta, long wings ``wing_width`` points further out on listed strikes."""
    sp = pick_by_delta(rows, "P", short_delta, max_miss).strike
    sc = pick_by_delta(rows, "C", short_delta, max_miss).strike
    listed_set = set(listed)
    lp, lc = sp - wing_width, sc + wing_width
    for k in (lp, lc):
        if k not in listed_set:
            raise LookupError(f"wing strike {k:g} is not listed")
    s = CondorStrikes(lp, sp, sc, lc)
    if not (s.long_put < s.short_put < s.short_call < s.long_call):
        raise ValueError(f"strikes out of order: {s}")
    return s


def condor_risk(credit: float, strikes: CondorStrikes, qty: int = 1,
                multiplier: int = 100) -> dict[str, float]:
    """Max profit, max loss and breakevens (per the whole position, in dollars / points)."""
    if credit <= 0:
        raise ValueError("credit must be positive (points received)")
    width = max(strikes.put_width, strikes.call_width)
    return {
        "max_profit": credit * multiplier * qty,
        "max_loss": (width - credit) * multiplier * qty,
        "breakeven_low": strikes.short_put - credit,
        "breakeven_high": strikes.short_call + credit,
    }


# --- pre-close risk check -----------------------------------------------------------------------


@dataclass(frozen=True)
class OptionPosition:
    symbol: str
    expiry: str  # YYYYMMDD
    strike: float
    right: str
    quantity: float  # signed: negative = short
    delta: float | None = None  # per contract, model delta


@dataclass(frozen=True)
class Alert:
    level: str  # "WARN" or "ALERT"
    message: str


@dataclass(frozen=True)
class RiskLimits:
    """Illustrative thresholds, not recommendations."""

    near_strike_points: float = 15.0  # short strike within this many index points of spot
    minutes_before_close: float = 30.0  # start alerting about same-day expiries
    max_abs_net_delta: float = 5.0  # sum of delta * quantity, in contracts of delta


@dataclass
class RiskReport:
    alerts: list[Alert] = field(default_factory=list)
    net_delta: float = 0.0

    @property
    def worst(self) -> str:
        levels = {a.level for a in self.alerts}
        return "ALERT" if "ALERT" in levels else ("WARN" if levels else "OK")


def evaluate_preclose(positions: Iterable[OptionPosition], spot: float, now: datetime,
                      minutes_to_close: float | None,
                      limits: RiskLimits | None = None) -> RiskReport:
    """Alerts only. Nothing here closes, rolls or hedges anything."""
    limits = limits or RiskLimits()
    today = zero_dte_expiry(now)
    rep = RiskReport()
    for p in positions:
        if p.delta is not None and not math.isnan(p.delta):
            rep.net_delta += p.delta * p.quantity
        if p.quantity >= 0:
            continue
        tag = f"short {abs(p.quantity):g} {p.symbol} {p.expiry} {p.strike:g}{p.right}"
        itm = (spot > p.strike) if p.right == "C" else (spot < p.strike)
        dist = abs(spot - p.strike)
        if p.expiry == today:
            if itm:
                rep.alerts.append(Alert("ALERT", f"{tag} is IN THE MONEY (spot {spot:.2f})"))
            elif dist <= limits.near_strike_points:
                rep.alerts.append(Alert("ALERT", f"{tag} is {dist:.1f} pts from spot {spot:.2f}"))
            if minutes_to_close is not None and minutes_to_close <= limits.minutes_before_close:
                rep.alerts.append(
                    Alert("WARN", f"{tag} expires today; {minutes_to_close:.0f} min to the close")
                )
        elif p.expiry < today:
            rep.alerts.append(Alert("ALERT", f"{tag} has a past expiry: check for assignment"))
        elif itm:
            rep.alerts.append(Alert("WARN", f"{tag} is in the money"))
    if abs(rep.net_delta) > limits.max_abs_net_delta:
        rep.alerts.append(
            Alert("WARN", f"net option delta {rep.net_delta:+.2f} exceeds +/-{limits.max_abs_net_delta:g}")
        )
    return rep


# --- thin ib_async wrappers (work against the offline DemoIB too) --------------------------------


def chain_rows(ib: Any, expiry: str, strikes: Sequence[float], batch: int = 50) -> list[ChainRow]:
    """Qualify SPXW calls and puts at ``strikes`` and read quotes and model greeks in batches."""
    from .contracts import qualify_all, spxw_option
    from .marketdata import snapshot

    contracts = [spxw_option(expiry, k, r) for k in strikes for r in ("C", "P")]
    for c in contracts:
        check_spxw_option(c, expiry)
    rows: list[ChainRow] = []
    for part in chunked(contracts, batch):
        qualify_all(ib, part)
        for c, q in zip(part, snapshot(ib, part), strict=True):
            rows.append(ChainRow(c.strike, c.right, q.bid, q.ask, q.delta, q.iv))
        ib.sleep(1.0)  # be gentle with pacing between batches
    return rows


def option_positions(ib: Any, account: str = "") -> list[OptionPosition]:
    """Option positions with model deltas (portfolio + one reqTickers call)."""
    items = [p for p in ib.portfolio(account) if p.position and p.contract.secType == "OPT"]
    tickers = ib.reqTickers(*[p.contract for p in items]) if items else []
    by_con = {t.contract.conId: t for t in tickers}
    out = []
    for p in items:
        c = p.contract
        g = getattr(by_con.get(c.conId), "modelGreeks", None)
        d = getattr(g, "delta", None) if g else None
        out.append(OptionPosition(c.symbol, c.lastTradeDateOrContractMonth, float(c.strike), c.right,
                                  float(p.position), d))
    return out
