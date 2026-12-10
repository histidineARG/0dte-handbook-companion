"""Fig 22-03 MODEL (book Figure 12-6): modeled ATM straddle at the prior close vs the realised S&P 500
close-to-close move on 2024-08-05 and 2025-04-02 to 2025-04-11. Two volatility inputs: the prior-close VIX
and the prior-close VIX1D (Cboe). Black-Scholes, T = 1/252, actual SPX points. Public data only."""
import numpy as np

from common import *
from model_options import MODEL_NOTE, panel, structures

DAYS = pd.to_datetime(["2024-08-05", "2025-04-02", "2025-04-03", "2025-04-04", "2025-04-07", "2025-04-08",
                       "2025-04-09", "2025-04-10", "2025-04-11"])
p = panel().reindex(DAYS)
sv = structures(p.prev_close.values, p.close.values, p.vix_prev.values / 100)
s1 = structures(p.prev_close.values, p.close.values, p.v1d_prev.values / 100)
sv.index = s1.index = DAYS
x = np.arange(len(DAYS))
fig, ax = new(FULL, 3.0)
ax.bar(x - 0.27, sv.straddle, 0.27, color=D3, edgecolor=INK, lw=0.3, label="Modeled straddle, prior-close VIX")
ax.bar(x, s1.straddle, 0.27, color="white", hatch="////", edgecolor=INK, lw=0.3,
       label="Modeled straddle, prior-close VIX1D")
ax.bar(x + 0.27, sv.move, 0.27, color=D1, edgecolor=INK, lw=0.3, label="|close-to-close| move")
for i in range(len(DAYS)):
    ax.text(x[i] + 0.27, sv.move.iloc[i] + 6, f"{sv.move.iloc[i] / sv.straddle.iloc[i]:.1f}×", ha="center", fontsize=5.2, zorder=5, bbox=dict(facecolor="white", edgecolor="none", pad=0.3))
ax.set_xticks(x, [f"{d:%b %-d}" + ("\n2024" if d.year == 2024 else "") for d in DAYS], fontsize=6)
ax.set_ylabel("SPX points"); ax.legend(fontsize=5.8, loc="upper left")
ax.set_title("Modeled prior-close straddle vs realised S&P 500 move on shock days", fontsize=8.5)
rows = {}
for d in DAYS:
    rows[str(d.date())] = {"gap_pct": round(float((p.open[d] / p.prev_close[d] - 1) * 100), 2),
                           "cc_pct": round(float((p.close[d] / p.prev_close[d] - 1) * 100), 2),
                           "vix_prev": float(p.vix_prev[d]), "vix1d_prev": float(p.v1d_prev[d]),
                           "straddle_vix": round(float(sv.straddle[d]), 1), "straddle_vix1d": round(float(s1.straddle[d]), 1),
                           "move": round(float(sv.move[d]), 1), "ratio_vix": round(float(sv.move[d] / sv.straddle[d]), 2),
                           "strangle_pl_vix": round(float(sv.strangle_actual_pts[d]), 1),
                           "fly_pl_vix": round(float(sv.iron_fly_actual_pts[d]), 1),
                           "put_vert_pl_vix": round(float(sv.put_vertical_actual_pts[d]), 1),
                           "call_vert_pl_vix": round(float(sv.call_vertical_actual_pts[d]), 1)}
record("fig22-03m", days=rows)
fig.tight_layout(rect=(0, 0.08, 1, 1))
save(fig, "fig22-03_straddle_vs_realized_shock_days_model", tight=False, source=
     f"S&P 500 from Yahoo Finance; VIX and VIX1D from Cboe. {MODEL_NOTE} Labels: realised ÷ VIX-priced straddle.")
