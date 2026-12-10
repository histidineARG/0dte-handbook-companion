"""Fixed-rule comparison of a same-day (0DTE) and a previous-close (1DTE) covered-call model (Chapter 6, Figure 6-9).

Illustrative accounting only; never connects to a broker and uses no option quotes.

Rules (fixed before the first run and unchanged since; see RULES):
* One SPY share is held continuously from the initial close; option amounts are per share, premium cash is kept
  (no interest, no dividends, no borrowing).
* 1DTE: sell a call at the previous session's close, expiring at the next session's close.
  0DTE: sell a call at the current session's open, expiring at that session's close.
* Strike: first whole dollar above the entry price; after expiry an in-the-money amount of more than 0 and less than $3
  keeps the same strike for the next call.
* Volatility, for BOTH entries: the VIX1D close of the immediately preceding session. No same-day VIX1D value enters a price.
* Price: Black-Scholes call, r = q = 0, T = 1/252 (business-day convention). Settlement: cash debit max(close - strike, 0).
* Optional fixed haircut per sale, subtracted without a floor at zero; optional volatility multiplier.
Missing or non-positive inputs raise an error; nothing is forward-filled.
"""
from __future__ import annotations

import math
import statistics
from datetime import date

RULES = {
    "initial_close": "2022-11-10",
    "data_cutoff": "2026-10-30",
    "windows": {"first_edition": "2023-11-10", "extended": "2026-10-30"},
    "vol_sensitivity_multipliers": [0.85, 1.0, 1.15],
    "premium_haircut_per_share": [0.0, 0.02],
    "main_vol_multiplier": 1.0,
    "T_business_years": 1 / 252,
}


def call_price(spot, strike, sigma, time):
    """Black-Scholes European call, r = q = 0."""
    if spot <= 0 or strike <= 0 or sigma < 0 or time < 0:
        raise ValueError("invalid pricing input")
    if sigma == 0 or time == 0:
        return max(spot - strike, 0.0)
    st = sigma * math.sqrt(time)
    d1 = (math.log(spot / strike) + .5 * st * st) / st
    cdf = lambda x: .5 * (1 + math.erf(x / math.sqrt(2)))
    return max(spot * cdf(d1) - strike * cdf(d1 - st), 0.0)


def rows_from_frame(frame):
    """Rows (dicts) from a DataFrame indexed by date with columns open, close, vix1d_close."""
    rows = []
    for stamp, rec in frame.iterrows():
        x = {"date": stamp.strftime("%Y-%m-%d"), **{k: float(rec[k]) for k in ("open", "close", "vix1d_close")}}
        if any(not math.isfinite(x[k]) or x[k] <= 0 for k in ("open", "close", "vix1d_close")):
            raise ValueError("missing/nonpositive required input: " + x["date"])
        rows.append(x)
    if [x["date"] for x in rows] != sorted(set(x["date"] for x in rows)):
        raise ValueError("unsorted/duplicate dates")
    return rows


def simulate(rows, mode, end, vol_multiplier=1.0, haircut=0.0):
    """Return (equity curve, option ledger) for mode '0DTE', '1DTE' or 'SPY' (stock only) up to date `end`."""
    if mode not in ("0DTE", "1DTE", "SPY") or vol_multiplier <= 0 or haircut < 0:
        raise ValueError("invalid scenario")
    days = [x for x in rows if x["date"] <= end]
    if len(days) < 2:
        raise ValueError("insufficient window")
    cash = 0.0
    previous_strike = None
    retain = False
    ledger = []
    curve = [{"date": days[0]["date"], "nav": days[0]["close"], "stock_close": days[0]["close"]}]
    for previous, current in zip(days, days[1:]):
        if mode == "SPY":
            curve.append({"date": current["date"], "nav": current["close"], "stock_close": current["close"]})
            continue
        entry = previous["close"] if mode == "1DTE" else current["open"]
        strike = previous_strike if retain else float(math.floor(entry) + 1)
        sigma = previous["vix1d_close"] / 100 * vol_multiplier
        premium = call_price(entry, strike, sigma, RULES["T_business_years"])
        payoff = max(current["close"] - strike, 0.0)
        cash += premium - haircut - payoff
        nav = current["close"] + cash
        if nav <= 0:
            raise ValueError("nonpositive model equity")
        ledger.append({"entry_date": previous["date"] if mode == "1DTE" else current["date"],
                       "entry_reference": "close" if mode == "1DTE" else "open",
                       "expiry_date": current["date"], "vol_source_date": previous["date"],
                       "entry_spy": entry, "strike": strike, "sigma": sigma,
                       "gross_premium": premium, "haircut": haircut, "intrinsic_debit": payoff,
                       "strike_retained_from_prior": retain, "stock_close": current["close"], "nav": nav})
        curve.append({"date": current["date"], "nav": nav, "stock_close": current["close"]})
        previous_strike = strike
        retain = 0 < payoff < 3
    return curve, ledger


def metrics(curve, ledger):
    nav = [x["nav"] for x in curve]
    stock = [x["stock_close"] for x in curve]
    rr = [b / a - 1 for a, b in zip(nav, nav[1:])]
    sr = [b / a - 1 for a, b in zip(stock, stock[1:])]
    days = (date.fromisoformat(curve[-1]["date"]) - date.fromisoformat(curve[0]["date"])).days
    peak = nav[0]
    mdd = 0
    for v in nav:
        peak = max(peak, v)
        mdd = min(mdd, v / peak - 1)
    xm, ym = statistics.mean(rr), statistics.mean(sr)
    cov = sum((a - xm) * (b - ym) for a, b in zip(rr, sr)) / (len(rr) - 1)
    return {"cumulative_return_pct": (nav[-1] / nav[0] - 1) * 100,
            "cagr_pct": ((nav[-1] / nav[0]) ** (365.25 / days) - 1) * 100,
            "daily_close_max_drawdown_pct": mdd * 100,
            "annualized_daily_close_vol_pct": statistics.stdev(rr) * math.sqrt(252) * 100,
            "beta_vs_spy": cov / statistics.variance(sr), "n_trades": len(ledger),
            "n_return_observations": len(rr), "initial_nav_per_share": nav[0], "terminal_nav_per_share": nav[-1],
            "gross_premiums_per_share": sum(x["gross_premium"] for x in ledger),
            "intrinsic_debits_per_share": sum(x["intrinsic_debit"] for x in ledger),
            "haircuts_per_share": sum(x["haircut"] for x in ledger),
            "retained_strike_entries": sum(x["strike_retained_from_prior"] for x in ledger)}


def run_all(rows):
    """Every window / mode / haircut combination, the extended-window curves and the volatility sensitivity grid."""
    result = {"units": "One continuously held SPY share plus cash; price-only model. Returns are cumulative unless CAGR is named.",
              "windows": {}, "sensitivity": []}
    curves = {}
    for label, end in RULES["windows"].items():
        result["windows"][label] = {}
        for mode in ("SPY", "0DTE", "1DTE"):
            for haircut in ([0] if mode == "SPY" else RULES["premium_haircut_per_share"]):
                curve, ledger = simulate(rows, mode, end, haircut=haircut)
                key = mode if mode == "SPY" else f"{mode}_haircut_{haircut:.2f}"
                result["windows"][label][key] = metrics(curve, ledger)
                if label == "extended":
                    curves[key] = curve
        for mult in RULES["vol_sensitivity_multipliers"]:
            for haircut in RULES["premium_haircut_per_share"]:
                for mode in ("0DTE", "1DTE"):
                    c, l = simulate(rows, mode, end, mult, haircut)
                    result["sensitivity"].append({"window": label, "mode": mode, "vol_multiplier": mult,
                                                  "haircut": haircut, **metrics(c, l)})
    return result, curves
