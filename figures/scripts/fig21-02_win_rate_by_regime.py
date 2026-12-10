"""Fig 21-02 (2026 edition, new): win rate and mean P/L of five short-premium structures on SPXW next-day
expiries, by trend x VIX regime, from end-of-day option chains.

Structures (short_premium_daily.csv): 10-wide put and call verticals at 0.10Δ, the iron condor made of both,
an iron butterfly with wings at ±1.5x the straddle-implied move, a 0.16Δ short strangle. Sold at the bid,
bought at the ask, held from the T-1 close to settlement at the close of T (end-of-day proxy, not intraday
0DTE; no commissions). Mean P/L is shown per unit of max loss (strangle: per unit of the ATM straddle, since
it has no finite max loss). Bear + low VIX (1 day) is omitted. Regimes as in Fig 21-01.
"""
import numpy as np

from common import *
from own_chains import SHORT, STRATS, available, premium, strategy_table

CELLS = [("bull", "low"), ("bull", "mid"), ("bull", "high"), ("bear", "mid"), ("bear", "high")]
SHADES = [D3, D2, D1, "white", "0.15"]
HATCH = ["", "", "", "///", ""]


def main():
    s = premium()
    t = strategy_table(s[s.underlying == "SPXW"]).set_index(["trend", "vix_tercile", "strategy"])
    names = list(STRATS.values())
    x = np.arange(len(names)); w = 0.16
    fig, (a1, a2) = new(FULL, 4.0, nrows=2, sharex=True)
    for j, (tr, v) in enumerate(CELLS):
        wr = [t.loc[(tr, v, k), "win_rate"] for k in names]
        mr = [t.loc[(tr, v, k), "mean_r"] * 100 for k in names]
        kw = dict(color=SHADES[j], edgecolor=INK, lw=0.3, hatch=HATCH[j])
        n = int(t.loc[(tr, v, names[0]), "n"])
        a1.bar(x + (j - 2) * w, wr, w, label=f"{tr} / {v} VIX (n≈{n})", **kw)
        a2.bar(x + (j - 2) * w, mr, w, **kw)
    a1.set_ylim(0, 100); a1.set_ylabel("Win rate (%)")
    a1.legend(fontsize=5.5, ncol=3, loc="lower center", frameon=True, framealpha=1)
    a2.axhline(0, color=INK, lw=0.5)
    a2.set_ylabel("Mean P/L, % of max loss\n(strangle: % of straddle)")
    a2.set_xticks(x, list(SHORT.values()), fontsize=6.5)
    a1.set_title("SPXW next-day short premium by trend × VIX regime", fontsize=9)
    rec = {}
    for tr, v in CELLS:
        for k, key in zip(names, STRATS):
            r = t.loc[(tr, v, k)]
            rec[f"{key}_{tr}_{v}_win"] = r.win_rate
            rec[f"{key}_{tr}_{v}_mean_pnl"] = r.mean_pnl
            rec[f"{key}_{tr}_{v}_mean_r_pct"] = r.mean_r * 100
            rec[f"{key}_{tr}_{v}_n"] = int(r.n)
    record("fig21-02", **rec)
    save(fig, "fig21-02_win_rate_by_regime",
         "End-of-day SPXW chains. Bid/ask fills at the T−1 close, settled "
         "at the SPX close of the expiry day (end-of-day proxy, not intraday 0DTE). No commissions.")


if available("short_premium_daily.csv", "underlying_daily.csv"):
    main()
