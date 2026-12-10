"""Black-Scholes price and greeks (no dividends, r configurable).

Used for payoff/greeks displays and the offline demo. Live strategies use IB's model greeks.
Theta is returned per calendar day; vega per 1 vol point (0.01).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

SQRT2 = math.sqrt(2.0)


def _n_cdf(x: float) -> float:
    return 0.5 * math.erfc(-x / SQRT2)


def _n_pdf(x: float) -> float:
    return math.exp(-0.5 * x * x) / math.sqrt(2 * math.pi)


@dataclass(frozen=True)
class Greeks:
    price: float
    delta: float
    gamma: float
    theta: float
    vega: float


def bs(spot: float, strike: float, t_years: float, vol: float, right: str, r: float = 0.0) -> Greeks:
    right = right.upper()
    if t_years <= 0 or vol <= 0:
        intrinsic = max(0.0, spot - strike) if right == "C" else max(0.0, strike - spot)
        delta = (1.0 if spot > strike else 0.0) if right == "C" else (-1.0 if spot < strike else 0.0)
        return Greeks(intrinsic, delta, 0.0, 0.0, 0.0)
    sq = vol * math.sqrt(t_years)
    d1 = (math.log(spot / strike) + (r + 0.5 * vol * vol) * t_years) / sq
    d2 = d1 - sq
    disc = math.exp(-r * t_years)
    pdf = _n_pdf(d1)
    gamma = pdf / (spot * sq)
    vega = spot * pdf * math.sqrt(t_years) / 100.0
    if right == "C":
        price = spot * _n_cdf(d1) - strike * disc * _n_cdf(d2)
        delta = _n_cdf(d1)
        theta = (-spot * pdf * vol / (2 * math.sqrt(t_years)) - r * strike * disc * _n_cdf(d2)) / 365
    else:
        price = strike * disc * _n_cdf(-d2) - spot * _n_cdf(-d1)
        delta = _n_cdf(d1) - 1.0
        theta = (-spot * pdf * vol / (2 * math.sqrt(t_years)) + r * strike * disc * _n_cdf(-d2)) / 365
    return Greeks(price, delta, gamma, theta, vega)


def one_day_sigma(spot: float, vol: float, days: float = 1.0) -> float:
    """Expected 1-sigma move in points over ``days`` trading days: S * vol * sqrt(days/252)."""
    return spot * vol * math.sqrt(days / 252.0)
