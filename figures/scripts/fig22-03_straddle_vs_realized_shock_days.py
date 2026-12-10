"""Fig 22-03 (2026 edition, new): the SPXW next-day ATM straddle quoted at the prior close versus the SPX
close-to-close move, 2024-08-05 and 2025-04-02 to 2025-04-11, from end-of-day chains.

Straddle = implied_move (ATM straddle mid at the T-1 close) from short_premium_daily.csv; realised =
|close T - close T-1| (SPX). End-of-day proxy: the position is entered at the previous close.
"""
import numpy as np
import pandas as pd

from common import *
from own_chains import available, premium

DAYS = ["2024-08-05", "2025-04-02", "2025-04-03", "2025-04-04", "2025-04-07", "2025-04-08", "2025-04-09",
        "2025-04-10", "2025-04-11"]


def main():
    s = premium()
    x = s[(s.underlying == "SPXW") & s.date.isin(pd.to_datetime(DAYS))].set_index("date").sort_index()
    lab = [d.strftime("%b %-d\n%Y") if d.year == 2024 else d.strftime("%b %-d") for d in x.index]
    i = np.arange(len(x))
    fig, ax = new(FULL, 2.6)
    ax.bar(i - 0.2, x.implied_move, 0.4, color=D3, edgecolor=INK, lw=0.3, label="ATM straddle at the prior close")
    ax.bar(i + 0.2, x.realized_abs, 0.4, color=D1, edgecolor=INK, lw=0.3, label="|close-to-close| move")
    for k, (im, ra) in enumerate(zip(x.implied_move, x.realized_abs)):
        ax.text(k + 0.2, ra + 6, f"{ra / im:.1f}×", ha="center", fontsize=6)
    ax.set_xticks(i, lab, fontsize=6.5); ax.set_ylabel("SPX points"); ax.legend(fontsize=6, frameon=False)
    ax.set_title("Prior-close SPXW straddle vs realised SPX move on shock days", fontsize=9)
    record("fig22-03", **{f"{d.date()}_{c}": float(x.loc[d, col]) for d in x.index
                          for c, col in [("straddle", "implied_move"), ("realized", "realized_abs")]})
    save(fig, "fig22-03_straddle_vs_realized_shock_days",
         "End-of-day SPXW chains and daily SPX closes. Labels: realised ÷ straddle.")


if available("short_premium_daily.csv", "underlying_daily.csv"):
    main()
