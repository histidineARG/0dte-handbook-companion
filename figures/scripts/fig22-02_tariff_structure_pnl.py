"""Fig 22-02 (2026 edition, new): SPXW next-day short-premium results on tariff event days vs other days,
and on escalation vs de-escalation days, 2018-2026, from end-of-day option chains.

Rows: short_premium_daily.csv (SPXW, expiry on or after 2018-03-01) joined on the expiry date to the
effective trading day of each event in figures/data/public/tariff_events.csv. Entry at the T-1 close
(end-of-day proxy, not intraday 0DTE): an after-close or weekend event is already inside the position, a
pre-open or intraday event arrives while it is held. Event samples are small (26-35 expiries).
"""
import numpy as np

from common import *
from own_chains import SHORT, STRATS, available, events_joined, strategy_table

GROUPS = [("none", "No event"), ("event", "Any tariff event"), ("escalation", "Escalation"),
          ("de-escalation", "De-escalation")]
SH = [D3, D1, "0.15", "white"]
HA = ["", "", "", "///"]


def main():
    s = events_joined()
    x = s[(s.underlying == "SPXW") & (s.date >= "2018-03-01")].copy()
    tabs = {"none": strategy_table(x[~x.event], by=()), "event": strategy_table(x[x.event], by=())}
    for d in ("escalation", "de-escalation"):
        tabs[d] = strategy_table(x[x.direction == d], by=())
    names = list(STRATS.values())
    xx = np.arange(len(names)); w = 0.2
    fig, (a1, a2) = new(FULL, 4.0, nrows=2, sharex=True)
    rec = {}
    for j, (k, lab) in enumerate(GROUPS):
        t = tabs[k].set_index("strategy").loc[names]
        kw = dict(color=SH[j], edgecolor=INK, lw=0.3, hatch=HA[j])
        a1.bar(xx + (j - 1.5) * w, t.win_rate, w, label=f"{lab} (n≈{int(t.n.max())})", **kw)
        a2.bar(xx + (j - 1.5) * w, t.mean_r * 100, w, **kw)
        for key, nm in zip(STRATS, names):
            for c in ("n", "win_rate", "mean_pnl", "mean_r", "p5_pnl", "worst_pnl"):
                rec[f"{k}_{key}_{c}"] = int(t.loc[nm, c]) if c == "n" else t.loc[nm, c]
    a1.set_ylim(0, 100); a1.set_ylabel("Win rate (%)")
    a1.legend(fontsize=5.5, ncol=2, loc="lower center", frameon=True, framealpha=1)
    a2.axhline(0, color=INK, lw=0.5); a2.set_ylabel("Mean P/L, % of max loss\n(strangle: % of straddle)")
    a2.set_xticks(xx, list(SHORT.values()), fontsize=6.5)
    a1.set_title("SPXW next-day short premium on tariff event days, 2018–2026", fontsize=9)
    record("fig22-02", **rec)
    save(fig, "fig22-02_tariff_structure_pnl",
         "End-of-day SPXW chains joined to the public tariff event list; "
         "bid/ask fills, T−1 close to expiry close (end-of-day proxy).")


if available("short_premium_daily.csv", "underlying_daily.csv", "gaps_daily.csv"):
    main()
