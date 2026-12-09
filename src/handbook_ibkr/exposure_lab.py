"""Offline synthetic USD exposure lab. No broker imports, connections or orders."""

from __future__ import annotations

import math
from collections import defaultdict
from numbers import Real


def summarize(rows, benchmark_price, nav):
    """All theta inputs: USD per underlying unit per calendar model day.

    Quantities are signed; option delta/theta are for one LONG option unit.
    Stock multiplier=1, option multiplier=contract specification (100 here).
    Each row declares kind (STK/C/P) and one common synthetic snapshot_id.
    Snapshot labels are checked for consistency, not market-data freshness.
    Positive option Theta is allowed; its sign depends on the pricing model.
    Missing data raises: never silently treat unavailable Greeks/betas as zero.
    """

    def finite_real(value):
        return isinstance(value, Real) and not isinstance(value, bool) and math.isfinite(value)

    if not finite_real(benchmark_price) or benchmark_price <= 0:
        raise ValueError("positive finite benchmark price required")
    if not finite_real(nav) or nav <= 0:
        raise ValueError("positive finite synthetic NAV required")
    detail = []
    underlying_inputs = {}
    snapshot = None
    for original in rows:
        row = dict(original)
        for label in ("strategy", "label", "underlying", "kind", "snapshot_id"):
            if not isinstance(row.get(label), str) or not row[label].strip():
                raise ValueError(f"nonempty {label} required")
        if row["kind"] not in {"STK", "C", "P"}:
            raise ValueError("supported kinds are STK, C and P")
        if snapshot is not None and row["snapshot_id"] != snapshot:
            raise ValueError("all rows must use the same declared snapshot")
        snapshot = row["snapshot_id"]
        if row.get("currency") != "USD" or row.get("theta_basis") != "calendar_model_day":
            raise ValueError("all rows must use USD and calendar_model_day")
        keys = ("quantity", "multiplier", "delta", "theta", "underlying_price", "beta")
        if any(k not in row or not finite_real(row[k]) for k in keys):
            raise ValueError("missing or nonfinite exposure input")
        if row["underlying_price"] <= 0 or row["multiplier"] <= 0:
            raise ValueError("positive underlying price and multiplier required")
        row.update({k: float(row[k]) for k in keys})
        if row["kind"] == "STK" and (row["multiplier"] != 1 or row["delta"] != 1 or row["theta"] != 0):
            raise ValueError("stock requires multiplier 1, delta 1 and theta 0")
        if row["kind"] == "C" and not 0 <= row["delta"] <= 1:
            raise ValueError("call delta must use the 0 to 1 fraction convention")
        if row["kind"] == "P" and not -1 <= row["delta"] <= 0:
            raise ValueError("put delta must use the -1 to 0 fraction convention")
        current = (row["underlying_price"], row["beta"])
        if row["underlying"] in underlying_inputs and current != underlying_inputs[row["underlying"]]:
            raise ValueError("same underlying requires matching price and beta inputs")
        underlying_inputs[row["underlying"]] = current
        units = row["quantity"] * row["multiplier"]
        own_delta = units * row["delta"]
        beta_dollars = own_delta * row["underlying_price"] * row["beta"]
        detail.append(
            dict(
                row,
                own_underlying_delta=own_delta,
                beta_dollar_delta=beta_dollars,
                spy_equivalent_delta=beta_dollars / benchmark_price,
                theta_usd_per_calendar_model_day=units * row["theta"],
            )
        )
    if not detail:
        raise ValueError("explicit portfolio rows required")
    groups = defaultdict(lambda: {"beta_dollar_delta": 0.0, "theta_usd_per_calendar_model_day": 0.0})
    for row in detail:
        for key in groups[row["strategy"]]:
            groups[row["strategy"]][key] += row[key]
    dollar_delta = sum(row["beta_dollar_delta"] for row in detail)
    theta = sum(row["theta_usd_per_calendar_model_day"] for row in detail)
    return {
        "source": "SYNTHETIC TEACHING INPUTS; no account read",
        "rows": detail,
        "by_strategy": dict(groups),
        "benchmark_price": benchmark_price,
        "synthetic_nav": nav,
        "beta_dollar_delta": dollar_delta,
        "spy_equivalent_delta": dollar_delta / benchmark_price,
        "pnl_spy_up_1pct_local": dollar_delta * 0.01,
        "pnl_spy_down_1pct_local": -dollar_delta * 0.01,
        "nav_pct_spy_up_1pct_local": dollar_delta * 0.01 / nav * 100,
        "theta_usd_per_calendar_model_day": theta,
        "absolute_theta_nav_pct_per_calendar_model_day": abs(theta) / nav * 100,
        "gross_beta_dollar_delta": sum(abs(row["beta_dollar_delta"]) for row in detail),
    }
