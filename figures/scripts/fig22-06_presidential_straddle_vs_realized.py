"""Fig 22-06 (2026 edition, new): the ten largest SPX moves on presidential-statement sessions that have a
next-day SPXW expiry, the ATM straddle quoted at the prior close versus the realised close-to-close move.

Ranking: |gap| for off-hours statements, |open-to-close| for intraday ones (pres_top, require_straddle=True).
Straddle = implied_move (ATM straddle mid at the T-1 close) from short_premium_daily.csv; realised =
|close T - close T-1| (SPX). The session-wide ranking (with 2018-2022 days that have no SPXW expiry) is in the
chapter notebook. End-of-day proxy.
"""
import numpy as np

from common import *
from own_chains import available, last_session, pres_sessions, pres_top


def main():
    x = pres_top(pres_sessions(), n=10, require_straddle=True).sort_values("date").reset_index(drop=True)
    tag = {"intraday": "I", "off_hours": "O", "mixed": "M"}
    lab = [f"{d:%b %-d}\n{d:%Y}\n({tag[g]})" for d, g in zip(x.date, x.timing_group)]
    i = np.arange(len(x))
    fig, ax = new(FULL, 2.8)
    ax.bar(i - 0.2, x.implied_move, 0.4, color=D3, edgecolor=INK, lw=0.3, label="ATM straddle at the prior close")
    ax.bar(i + 0.2, x.realized_cc_pts, 0.4, color=D1, edgecolor=INK, lw=0.3, label="|close-to-close| move")
    for k, (ra, q) in enumerate(zip(x.realized_cc_pts, x.realized_over_straddle)):
        ax.text(k + 0.2, ra + 6, f"{q:.1f}×", ha="center", fontsize=6)
    ax.set_xticks(i, lab, fontsize=5.8); ax.set_ylabel("SPX points"); ax.legend(fontsize=6, frameon=False)
    ax.set_title("Prior-close straddle vs realised move, largest statement sessions", fontsize=8.5)
    rec = {}
    for _, r in x.iterrows():
        d = str(r.date.date())
        for c in ("move_used", "close_to_close_pct", "implied_move", "realized_cc_pts", "realized_over_straddle",
                  "strangle_pnl", "condor_pnl", "bfly_pnl"):
            rec[f"{d}_{c}"] = None if r[c] != r[c] else float(r[c])
        rec[f"{d}_timing"] = r.timing_group
    record("fig22-06", **rec)
    save(fig, "fig22-06_presidential_straddle_vs_realized",
         "End-of-day SPXW chains and daily SPX closes, and the public "
         f"presidential statement list; to {last_session().date()}. (I) intraday, (O) off-hours statement; "
         "labels: realised ÷ straddle.")


if available("short_premium_daily.csv", "underlying_daily.csv", "gaps_daily.csv"):
    main()
