"""Pure offline expiry-payoff core; no account or order helpers."""

from __future__ import annotations

from dataclasses import dataclass

@dataclass(frozen=True)
class PayoffLeg:
    kind: str  # "C", "P" or "STK"
    strike: float  # ignored for STK
    qty: float  # signed: + long, - short (contracts or shares)
    entry: float  # price per unit paid (+) at entry, e.g. option mid or stock cost
    multiplier: float = 100.0

def leg_value_at(leg: PayoffLeg, s: float) -> float:
    if leg.kind == "STK":
        return s
    if leg.kind == "C":
        return max(0.0, s - leg.strike)
    return max(0.0, leg.strike - s)

def pnl_at(legs: list[PayoffLeg], s: float) -> float:
    """Dollar P&L at expiry for underlying price s."""
    return sum(leg.qty * leg.multiplier * (leg_value_at(leg, s) - leg.entry) for leg in legs)

def pnl_curve(legs: list[PayoffLeg], prices) -> list[float]:
    return [pnl_at(legs, float(s)) for s in prices]
