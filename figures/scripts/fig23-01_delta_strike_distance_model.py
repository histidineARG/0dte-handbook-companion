"""Fig 23-01 MODEL (book Figure 13-4): distance from spot of the same-day SPX put and call at each target
Black-Scholes delta, priced at the VIX1D open (Cboe), median per period: 2022 (from 16 May 2022, the first
VIX1D open used) vs 2024-01-02 to the cutoff. Under a flat-vol model the distance in units of the ATM
straddle depends only on the delta, so it is the same in both periods (right panel, a reference, not a
measurement). Public data only."""
import numpy as np

from common import *
from model_options import DELTAS, MODEL_NOTE, itm_table, same_day_strikes

t = same_day_strikes()
tab = itm_table(t)
fig, (ax, ax2) = new(FULL, 2.9, ncols=2)
for per, mk, col in (("2022", "o", D1), ("2024–2026", "s", INK)):
    for cp, ls in (("p", "-"), ("c", "--")):
        g = tab[(tab.period == per) & (tab.right == cp)].sort_values("delta")
        ax.plot(g.delta, g.dist_pct.abs(), marker=mk, ms=3, color=col, ls=ls,
                label=f"{'puts' if cp == 'p' else 'calls'} {per}")
ax.set_xlabel("Target |delta|"); ax.set_ylabel("Median distance from spot (%)")
ax.set_xticks(DELTAS); ax.legend(fontsize=5.6); ax.set_title("Percent of spot", fontsize=8)
g = tab[(tab.period == "2024–2026")]
for cp, ls in (("p", "-"), ("c", "--")):
    gg = g[g.right == cp].sort_values("delta")
    ax2.plot(gg.delta, gg.dist_straddles.abs(), color=INK, ls=ls, marker="s", ms=3,
             label=f"{'puts' if cp == 'p' else 'calls'} (both periods)")
ax2.set_xlabel("Target |delta|"); ax2.set_ylabel("Distance in ATM straddles"); ax2.set_xticks(DELTAS)
ax2.legend(fontsize=5.6); ax2.set_title("ATM straddles (model: fixed)", fontsize=8)
fig.suptitle("Modeled same-day SPX strikes by delta, 2022 vs 2024–2026", fontsize=9)
n = t.dropna(subset=["period"]).groupby("period").date.nunique().to_dict()
record("fig23-01m", sessions=n, table=tab.round(4).to_dict(orient="records"))
fig.tight_layout(rect=(0, 0.08, 1, 1))
save(fig, "fig23-01_delta_strike_distance_model", tight=False, source=
     f"S&P 500 open/close from Yahoo Finance; VIX1D from Cboe. {MODEL_NOTE} Strikes chosen at the open at the "
     f"VIX1D open; sessions: 2022 n={n.get('2022', 0)}, 2024–2026 n={n.get('2024–2026', 0)}.")
