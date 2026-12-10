"""Fig 21-03 (2026 edition, new): tail losses of SPXW next-day short-premium structures by trend x VIX regime:
the 5th-percentile day and the worst day, in index points (x100 = dollars per contract), from end-of-day
option chains. Same sample, fills and regimes as Figs 21-01 and 21-02 (end-of-day proxy).
Verticals and the condor are 10 points wide, so their loss is capped near -10; the butterfly's wings scale
with the implied move and the strangle is uncapped.
"""
import numpy as np

from common import *
from own_chains import SHORT, STRATS, available, premium, strategy_table

CELLS = [("bull", "low"), ("bull", "mid"), ("bull", "high"), ("bear", "mid"), ("bear", "high")]
MARK = ["o", "s", "D", "^", "v"]


def main():
    s = premium()
    t = strategy_table(s[s.underlying == "SPXW"]).set_index(["trend", "vix_tercile", "strategy"])
    names = list(STRATS.values())
    fig, (a1, a2) = new(FULL, 3.4, ncols=2, sharey=True)
    y = np.arange(len(names))
    for j, (tr, v) in enumerate(CELLS):
        p5 = [t.loc[(tr, v, k), "p5_pnl"] for k in names]
        wo = [t.loc[(tr, v, k), "worst_pnl"] for k in names]
        kw = dict(marker=MARK[j], s=14, facecolor="white" if j >= 3 else D1, edgecolor=INK, lw=0.6, zorder=3)
        a1.scatter(p5, y + (j - 2) * 0.12, label=f"{tr} / {v} VIX", **kw)
        a2.scatter(wo, y + (j - 2) * 0.12, **kw)
    for a, title in [(a1, "5th-percentile day"), (a2, "Worst day")]:
        a.axvline(0, color=INK, lw=0.5); a.set_title(title, fontsize=8); a.set_xlabel("P/L, SPX points")
        a.grid(axis="x", color=D3, lw=0.4)
    a1.set_yticks(y, list(SHORT.values()), fontsize=6.5); a1.invert_yaxis()
    h, lab = a1.get_legend_handles_labels()
    a2.legend(h, lab, fontsize=6, loc="upper left")
    fig.suptitle("SPXW next-day short premium: tail losses by regime", fontsize=9)
    rec = {}
    for tr, v in CELLS:
        for k, key in zip(names, STRATS):
            rec[f"{key}_{tr}_{v}_p5"] = t.loc[(tr, v, k), "p5_pnl"]
            rec[f"{key}_{tr}_{v}_worst"] = t.loc[(tr, v, k), "worst_pnl"]
    x = s[s.underlying == "SPXW"]
    w = x.loc[x.strangle_pnl.idxmin()]
    record("fig21-03", worst_strangle_date=str(w.date.date()), worst_strangle_pnl=w.strangle_pnl, **rec)
    save(fig, "fig21-03_tail_losses_by_regime",
         "End-of-day SPXW chains (T−1 close to the "
         "expiry close). Note the different x scales.")


if available("short_premium_daily.csv", "underlying_daily.csv"):
    main()
