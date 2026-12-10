"""Fig 22-06 MODEL (book Figure 12-3): modeled ATM straddle at the prior close vs the realised S&P 500
close-to-close move on the ten largest presidential-statement sessions (ranked by |gap| for off-hours and
|open->close| for intraday statements; mixed sessions by the larger of the two).
Straddle = Black-Scholes value at the T-1 close and T-1 VIX close, T = 1/252, in actual SPX points.
Public data only."""
import numpy as np

from common import *
from model_options import MODEL_NOTE, next_day
from public_equity import bars, pres_sessions

ses = pres_sessions().set_index("date")
b = bars("SPX").set_index("date")
b = b.loc[b.index.isin(ses.index)].join(ses[["timing_group", "timings"]])
b["rank_move"] = np.where(b.timing_group == "off_hours", b.abs_gap,
                          np.where(b.timing_group == "intraday", b.abs_oc, np.maximum(b.abs_gap, b.abs_oc)))
top = b.nlargest(10, "rank_move").sort_index()
nd = next_day().reindex(top.index)
top["straddle"], top["move"] = nd.straddle, nd.move
top["ratio"] = top.move / top.straddle
top["strangle_pl"] = nd.strangle_actual_pts
x = np.arange(len(top))
fig, ax = new(FULL, 3.0)
ax.bar(x - 0.2, top.straddle, 0.4, color=D3, edgecolor=INK, lw=0.3, label="Modeled ATM straddle at the prior close")
ax.bar(x + 0.2, top.move, 0.4, color=D1, edgecolor=INK, lw=0.3, label="|close-to-close| move")
for i, r in enumerate(top.itertuples()):
    ax.text(i + 0.2, r.move + 8, f"{r.ratio:.1f}×", ha="center", fontsize=5.8)
lab = [f"{d:%b %-d}\n{d:%Y}\n{'intra' if g == 'intraday' else ('off' if g == 'off_hours' else 'mixed')}"
       for d, g in zip(top.index, top.timing_group)]
ax.set_xticks(x, lab, fontsize=5.6); ax.set_ylabel("SPX points")
ax.legend(fontsize=6, loc="upper left")
ax.set_title("Modeled straddle vs realised move, largest statement sessions", fontsize=8.5)
record("fig22-06m", sessions={str(d.date()): {"timing": r.timing_group, "rank_move_pct": round(r.rank_move, 2),
                                             "cc_pct": round(r.close_to_close_pct, 2), "straddle": round(r.straddle, 1),
                                             "move": round(r.move, 1), "ratio": round(r.ratio, 2),
                                             "strangle_pl": round(r.strangle_pl, 1)}
                              for d, r in top.iterrows()},
       n_move_gt_straddle=int((top.ratio > 1).sum()))
fig.tight_layout(rect=(0, 0.08, 1, 1))
save(fig, "fig22-06_presidential_straddle_vs_realized_model", tight=False, source=
     f"S&P 500 from Yahoo Finance; VIX from Cboe; public statement list. {MODEL_NOTE} "
     "Straddle priced at the prior-close VIX. Labels: realised ÷ modeled straddle.")
