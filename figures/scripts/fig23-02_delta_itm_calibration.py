"""Fig 23-02 (2026 edition, new): how often a delta-targeted SPXW next-day strike actually finished in the
money at the expiry close, 2022 vs 2024-2026, against the naive "delta = probability of ITM" line. From the
end-of-day option chains (chain_delta_map_daily.csv + SPX closes). Rows missing the target delta by more
than 0.02 are dropped. End-of-day proxy (T-1 close snapshot, settled at the SPX close of T).
"""
import numpy as np

from common import *
from own_chains import available, delta_map, delta_table


def main():
    t = delta_table(delta_map(), "SPXW")
    fig, (a1, a2) = new(FULL, 2.7, ncols=2, sharey=True)
    for ax, right in [(a1, "put"), (a2, "call")]:
        ax.plot([0, 0.32], [0, 32], color=D2, lw=0.6, ls=":", label="ITM rate = delta")
        for per, col, m in [("2022", D1, "o"), ("2024-2026", INK, "s")]:
            d = t[(t.period == per) & (t.right == right)].sort_values("target_delta")
            ax.plot(d.target_delta, d.itm_rate_pct, color=col, marker=m, ms=3, lw=0.8, label=per)
        ax.set_title(f"{right.title()}s", fontsize=8); ax.set_xlabel("Target |delta|")
        ax.set_xlim(0, 0.32); ax.set_ylim(0, 40)
    a1.set_ylabel("Finished in the money (%)"); a1.legend(fontsize=6)
    fig.suptitle("Delta vs realised ITM frequency, SPXW next-day strikes", fontsize=9)
    rec = {f"{r.right}_{int(round(r.target_delta * 100)):02d}_{r.period}_itm": r.itm_rate_pct for _, r in t.iterrows()}
    record("fig23-02", **rec)
    save(fig, "fig23-02_delta_itm_calibration",
         "End-of-day SPXW chains and daily SPX closes. Research finding, not a "
         "trading recommendation; small per-cell samples (≈200 per cell in 2022, ≈470–650 in 2024–2026).")


if available("chain_delta_map_daily.csv", "underlying_daily.csv"):
    main()
