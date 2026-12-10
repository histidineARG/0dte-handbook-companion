"""Fig 23-01 (2026 edition, new): where a delta-targeted SPXW strike sat in 2022 versus 2024-2026, from the
end-of-day option chains (chain_delta_map_daily.csv).

For each T-1 close and each target delta (0.05, 0.10, 0.16, 0.20, 0.30) the export picks the next-day-expiry
SPXW put and call whose stored delta is closest to the target; rows missing the target by more than 0.02 are
dropped. Left: median signed distance from spot in %; right: median |distance| in units of the ATM straddle
(the implied move). Stored deltas come from the vendor IV, which runs about 1.6x the straddle-implied IV on
these one-day chains, so delta levels are not internally consistent with the quotes (see Chapter 21).
"""
import numpy as np

from common import *
from own_chains import available, delta_map, delta_table

PERIODS = [("2022", D1, "o"), ("2024-2026", INK, "s")]


def main():
    c = delta_map()
    t = delta_table(c, "SPXW")
    last_entry = c[(c.period == "2024-2026") & (c.underlying == "SPXW") & c.one_day].date.max().date()
    fig, (a1, a2) = new(FULL, 2.7, ncols=2)
    for per, col, m in PERIODS:
        for right, ls in [("put", "-"), ("call", "--")]:
            d = t[(t.period == per) & (t.right == right)].sort_values("target_delta")
            a1.plot(d.target_delta, d.median_dist_pct, color=col, ls=ls, marker=m, ms=3, lw=0.8, label=f"{per} {right}s")
            a2.plot(d.target_delta, d.median_abs_dist_im, color=col, ls=ls, marker=m, ms=3, lw=0.8)
    a1.axhline(0, color=INK, lw=0.4)
    a1.set_xlabel("Target |delta|"); a1.set_ylabel("Median strike distance from spot (%)")
    a2.set_xlabel("Target |delta|"); a2.set_ylabel("Median |distance| in straddles")
    a1.legend(fontsize=5.5); a1.set_title("In % of spot", fontsize=8); a2.set_title("In units of the ATM straddle", fontsize=8)
    fig.suptitle("SPXW next-day strikes by delta: 2022 vs 2024–2026", fontsize=9)
    rec = {}
    for _, r in t.iterrows():
        k = f"{r.right}_{int(round(r.target_delta * 100)):02d}_{r.period}"
        rec[k + "_dist_pct"] = r.median_dist_pct; rec[k + "_dist_im"] = r.median_abs_dist_im; rec[k + "_n"] = int(r.n)
    record("fig23-01", **rec)
    save(fig, "fig23-01_delta_strike_distance",
         "End-of-day SPXW chains, next-day expiries, snapshot at the T−1 "
         f"close. 2022 = calendar 2022; 2024–2026 = 2024-01-02 to {last_entry} entries.")


if available("chain_delta_map_daily.csv", "underlying_daily.csv"):
    main()
