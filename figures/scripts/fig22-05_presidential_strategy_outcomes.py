"""Fig 22-05 (2026 edition, new): SPXW next-day short-premium results on presidential-statement sessions, split by
timing (off-hours vs intraday statement), versus all other sessions, 2018-01-01 to the data cutoff.

Rows: short_premium_daily.csv (SPXW) joined on the expiry date to the reaction session of each statement in
figures/data/public/presidential_events.csv (non_presidential rows and their sessions excluded). Entry at the T-1
close (end-of-day proxy, not intraday 0DTE): an off-hours statement is inside the position through the gap, an
intraday one arrives while it is held. Option rows exist for 83 of 109 event sessions (few next-day SPXW expiries
before 2022); the one mixed session (2025-06-23) is counted in "all events" only.
"""
import numpy as np

from common import *
from own_chains import SHORT, STRATS, available, last_session, pres_outcomes, pres_sessions

GROUPS = [("non_event", "Other sessions", D3, "///"), ("off_hours", "Off-hours statement", D1, ""),
          ("intraday", "Intraday statement", "0.1", "")]


def main():
    o = pres_outcomes(pres_sessions(), roots=("SPXW", "SPY", "QQQ"))
    t = o[o.root == "SPXW"].set_index(["strategy", "group"])
    keys = list(STRATS)
    xx = np.arange(len(keys)); w = 0.26
    fig, (a1, a2) = new(FULL, 4.0, nrows=2, sharex=True)
    for j, (g, lab, col, ha) in enumerate(GROUPS):
        win = [t.loc[(k, g), "win_rate"] for k in keys]
        pnl = [t.loc[(k, g), "mean_pnl"] for k in keys]
        n = [int(t.loc[(k, g), "n"]) for k in keys]
        kw = dict(color=col, edgecolor=INK, lw=0.3, hatch=ha)
        a1.bar(xx + (j - 1) * w, win, w, label=f"{lab} (n = {min(n):,}–{max(n):,})", **kw)
        a2.bar(xx + (j - 1) * w, pnl, w, **kw)
        for i, v in enumerate(pnl):
            a2.text(xx[i] + (j - 1) * w, v + (0.6 if v >= 0 else -0.6), f"{v:.1f}", ha="center",
                    va="bottom" if v >= 0 else "top", fontsize=5)
    a1.set_ylim(0, 118); a1.set_yticks(range(0, 101, 20)); a1.set_ylabel("Win rate (%)")
    a1.legend(fontsize=5, ncol=3, loc="upper center", frameon=False, handlelength=1.5, columnspacing=0.8)
    a2.axhline(0, color=INK, lw=0.5); a2.set_ylabel("Mean P/L (SPX points)")
    lo = min(t.mean_pnl.min(), 0)
    a2.set_ylim(lo * 1.35, 5)
    a2.set_xticks(xx, list(SHORT.values()), fontsize=6.5)
    a1.set_title("SPXW next-day short premium on statement sessions, 2018–2026", fontsize=9)
    rec = {}
    for _, r in o.iterrows():
        if r["n"]:
            for c in ("n", "win_rate", "mean_pnl", "median_pnl", "p5", "worst", "worst_date"):
                v = r[c]
                rec[f"{r.root}_{r.group}_{r.strategy}_{c}"] = int(v) if c == "n" else (str(v) if c == "worst_date" else v)
    record("fig22-05", **rec)
    save(fig, "fig22-05_presidential_strategy_outcomes",
         "End-of-day SPXW chains joined to the public presidential "
         f"statement list; bid/ask fills, T−1 close to expiry close (end-of-day proxy); to {last_session().date()}.")


if available("short_premium_daily.csv", "underlying_daily.csv", "gaps_daily.csv"):
    main()
