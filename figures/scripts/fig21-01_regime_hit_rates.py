"""Fig 21-01 (2026 edition, new): how often the next-day SPX move stayed inside the implied move, by trend x
VIX regime, under two definitions of "implied move", from end-of-day option chains.

Sample: every SPXW next-day expiry in short_premium_daily.csv (2,072 expiries, 2014-04-04 to 2026-10-30; data cutoff 2026-10-31).
Entry at the T-1 close (end-of-day proxy, not intraday 0DTE). Realised move = |SPX close T - close T-1|.
  (a) traded ATM straddle mid at the T-1 close (≈ the expected absolute move ≈ 0.8σ);
  (b) stored ATM IV 1σ move = prev_close x atm_iv x sqrt(1/365.25) (vendor IV; about 1.6x the straddle-implied IV; the 1σ band is about twice the traded straddle).
Trend: SPX above/below its 200-session average at T-1. Volatility: terciles of the entry-day VIX on this sample
(edges 15.10 / 19.21 at the 2026-10-31 cutoff; VIX closes < 5 dropped). Bear + low VIX has a single day and is not plotted.
"""
import numpy as np

from common import *
from own_chains import DATA_CUTOFF, available, hit_rates, premium


def main():
    s = premium()
    h = hit_rates(s).set_index(["trend", "vix_tercile"])
    cells = [("ALL", "ALL", "All days"), ("bull", "low", "Bull, low VIX"), ("bull", "mid", "Bull, mid VIX"),
             ("bull", "high", "Bull, high VIX"), ("bear", "mid", "Bear, mid VIX"), ("bear", "high", "Bear, high VIX")]
    x = np.arange(len(cells))
    a = [h.loc[(t, v), "hit_straddle_pct"] for t, v, _ in cells]
    b = [h.loc[(t, v), "hit_iv1sd_pct"] for t, v, _ in cells]
    n = [int(h.loc[(t, v), "n"]) for t, v, _ in cells]
    fig, ax = new(FULL, 3.2)
    ax.bar(x - 0.2, a, 0.4, color=D1, edgecolor=INK, lw=0.3, label="inside the traded ATM straddle (mid)")
    ax.bar(x + 0.2, b, 0.4, color=D3, edgecolor=INK, lw=0.3, hatch="///", label="inside the stored-IV 1σ move")
    for i in range(len(cells)):
        ax.text(x[i] - 0.2, a[i] + 1, f"{a[i]:.0f}", ha="center", fontsize=6)
        ax.text(x[i] + 0.2, b[i] + 1, f"{b[i]:.0f}", ha="center", fontsize=6)
    ax.set_xticks(x, [f"{c[2]}\nn={k:,}" for c, k in zip(cells, n)], fontsize=6)
    ax.set_ylim(0, 105); ax.set_ylabel("% of next-day expiries")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=6, frameon=False)
    lo, hi = s.attrs["vix_edges"]
    ax.set_title("Next-day SPX move inside the implied move, by regime", fontsize=9)
    rec = {f"{t}_{v}_{k}": h.loc[(t, v), c] for t, v, _ in cells for k, c in
           [("straddle", "hit_straddle_pct"), ("iv1sd", "hit_iv1sd_pct"), ("n", "n")]}
    record("fig21-01", data_cutoff=str(DATA_CUTOFF.date()), n_spxw=int(h.loc[("ALL", "ALL"), "n"]), vix_low_max=lo, vix_mid_max=hi, bear_low_n=int(h.loc[("bear", "low"), "n"]),
           median_straddle_over_iv_move=float(h.loc[("ALL", "ALL"), "median_straddle_over_iv_move"]), **rec)
    save(fig, "fig21-01_regime_hit_rates",
         "End-of-day SPXW chains (T−1 close entry). "
         f"Trend: SPX vs 200-day avg. VIX terciles ≤{lo:.2f} / ≤{hi:.2f}. Bear + low VIX (1 day) not shown.")


if available("short_premium_daily.csv", "underlying_daily.csv"):
    main()
