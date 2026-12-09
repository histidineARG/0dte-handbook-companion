"""Offline strategy/payoff lab. No broker imports, connection or submission path.

All legs have one underlying, one expiry, standard deliverables, and supplied entry
prices. Expiry P/L excludes dividends, financing, early exercise and assignment paths.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path

from .payoff import PayoffLeg, pnl_at


@dataclass(frozen=True)
class Example:
    name: str
    legs: tuple[PayoffLeg, ...]
    costs_usd: float = 0.0

    def __post_init__(self):
        if not self.legs or not math.isfinite(self.costs_usd) or self.costs_usd < 0:
            raise ValueError("nonempty legs and finite nonnegative costs required")
        for leg in self.legs:
            values = (leg.strike, leg.qty, leg.entry, leg.multiplier)
            if not all(math.isfinite(x) for x in values):
                raise ValueError("all leg values must be finite")
            if leg.kind not in {"C", "P", "STK"} or leg.qty == 0 or leg.entry < 0:
                raise ValueError("invalid leg kind, quantity or entry price")
            if leg.multiplier <= 0 or (leg.kind != "STK" and leg.strike <= 0):
                raise ValueError("positive option strike and multiplier required")
            if leg.kind == "STK" and leg.multiplier != 1:
                raise ValueError("stock quantities are shares; multiplier must be one")

    def pnl(self, price: float) -> float:
        if not math.isfinite(price) or price < 0:
            raise ValueError("terminal underlying price must be finite and nonnegative")
        return pnl_at(list(self.legs), price) - self.costs_usd

    def summary(self) -> dict:
        """Exact piecewise-linear expiry extrema on S>=0, not sampled-grid extrema.

        Null bounds indicate unbounded profit/loss. Zero-P/L intervals are reported
        separately rather than misrepresented as a finite set of break-even prices.
        """
        knots = sorted({0.0, *(x.strike for x in self.legs if x.kind != "STK")})
        values = [self.pnl(x) for x in knots]
        tail_slope = sum(x.qty * x.multiplier for x in self.legs if x.kind in {"C", "STK"})
        roots, intervals = [], []
        for left, right, vl, vr in zip(knots, knots[1:], values, values[1:], strict=False):
            if abs(vl) < 1e-9 and abs(vr) < 1e-9:
                intervals.append([left, right])
            elif vl * vr < 0:
                roots.append(left - vl * (right - left) / (vr - vl))
        roots.extend(k for k, v in zip(knots, values, strict=True) if abs(v) < 1e-9)
        if abs(tail_slope) > 1e-9:
            root = knots[-1] - values[-1] / tail_slope
            if root > knots[-1]:
                roots.append(root)
        elif abs(values[-1]) < 1e-9:
            intervals.append([knots[-1], None])
        # Drop isolated roots covered by a reported flat zero interval.
        roots = [x for x in roots if not any(lo <= x and (hi is None or x <= hi) for lo, hi in intervals)]
        return {
            "name": self.name,
            "synthetic": True,
            "valuation": "expiry only; S >= 0",
            "legs": [asdict(x) for x in self.legs],
            "total_costs_usd": self.costs_usd,
            "max_profit_usd": None if tail_slope > 1e-9 else max(values),
            "max_loss_usd": None if tail_slope < -1e-9 else max(0.0, -min(values)),
            "unbounded_profit": tail_slope > 1e-9,
            "unbounded_loss": tail_slope < -1e-9,
            "breakevens": sorted({round(x, 10) for x in roots}),
            "zero_pnl_intervals": intervals,
        }


def examples() -> dict[str, Example]:
    """Invented stock/index level 100; one option contract, multiplier 100."""
    return {
        "covered_call": Example(
            "covered_call", (PayoffLeg("STK", 0, 100, 100, 1), PayoffLeg("C", 105, -1, 2))
        ),
        "short_put": Example("short_put", (PayoffLeg("P", 95, -1, 2),)),
        "iron_condor": Example(
            "iron_condor",
            (
                PayoffLeg("P", 90, 1, 0.5),
                PayoffLeg("P", 95, -1, 1.5),
                PayoffLeg("C", 105, -1, 1.5),
                PayoffLeg("C", 110, 1, 0.5),
            ),
        ),
        "iron_butterfly": Example(
            "iron_butterfly",
            (
                PayoffLeg("P", 90, 1, 1),
                PayoffLeg("P", 100, -1, 4),
                PayoffLeg("C", 100, -1, 4),
                PayoffLeg("C", 110, 1, 1),
            ),
        ),
    }


def order_preview(name: str, example: Example | None = None) -> dict:
    """Non-executable teaching fields, NOT ib_async Order objects or broker messages.

    For the specified credit BAG, BUY means buy the signed leg representation at
    a negative price. Closing SELLs the identical BAG at a negative debit price.
    Do not generalize these signs to a differently oriented BAG or a single short.
    """
    ex = examples()[name] if example is None else example
    option_legs = [x for x in ex.legs if x.kind != "STK"]
    if not option_legs or any(not float(abs(x.qty)).is_integer() for x in option_legs):
        raise ValueError("order drafts require whole option quantities")
    combo = len(option_legs) > 1
    legs = [
        {
            "kind": x.kind,
            "strike": x.strike,
            "action": "BUY" if x.qty > 0 else "SELL",
            "ratio": int(abs(x.qty)) if combo or x.kind == "STK" else 1,
            "existing_position": x.kind == "STK",
            "multiplier": x.multiplier,
        }
        for x in ex.legs
    ]
    credit = -sum(x.qty * x.entry for x in ex.legs if x.kind != "STK")
    base = {
        "synthetic": True,
        "connected": False,
        "executable": False,
        "account": None,
        "qualified_contract_ids": None,
        "transmit": False,
        "time_in_force_example": "DAY",
        "quantity": 1 if combo else int(abs(option_legs[0].qty)),
        "legs": legs,
    }
    if combo:
        if credit <= 0 or len({x.multiplier for x in option_legs}) != 1:
            raise ValueError("combo exit lesson requires a net credit and matching option multipliers")
        base.update(
            {
                "entry": {"type": "LMT", "action": "BUY BAG", "limit": -credit},
                "exit_take_profit": {"action": "SELL SAME BAG", "type": "LMT", "limit": -credit / 2},
                "exit_stop_trigger_example": {
                    "action": "SELL SAME BAG",
                    "type": "STP",
                    "trigger": -credit * 1.5,
                },
                "exit_relation": "OCA design example after confirmed entry fill; not sent",
            }
        )
    else:
        leg = option_legs[0]
        call = leg.kind == "C"
        short = leg.qty < 0
        price = leg.entry
        close = "BUY TO CLOSE" if short else "SELL TO CLOSE"
        base.update(
            {
                "entry": {
                    "type": "LMT",
                    "action": ("SELL " if short else "BUY ") + ("CALL" if call else "PUT"),
                    "limit": price,
                },
                "exit_take_profit": {
                    "type": "LMT",
                    "action": close,
                    "limit": price * (0.5 if short else 1.5),
                },
                "exit_stop_trigger_example": {
                    "type": "STP",
                    "action": close,
                    "trigger": price * (1.5 if short else 0.5),
                },
                "entry_context": "Requires 100 already-held matching shares; not a buy/write order"
                if any(x.kind == "STK" for x in ex.legs)
                else "Option-only payoff; separately verify any cash funding or coverage claim",
            }
        )
    return base


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("output/strategy-lab"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    report = {}
    for name, example in examples().items():
        report[name] = {"payoff": example.summary(), "order_preview": order_preview(name)}
        with (args.out / f"{name}.csv").open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["terminal_underlying", "expiry_pnl_usd"])
            writer.writerows((s / 2, example.pnl(s / 2)) for s in range(301))
    (args.out / "examples.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"Offline synthetic examples written to {args.out}; no broker accessed")


if __name__ == "__main__":
    main()
