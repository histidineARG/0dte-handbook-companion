"""Fig 21-03 MODEL (book Figure 11-3): 5th-percentile and worst-day P/L (points at SPX 5,000) of the five
modeled next-day structures, by regime. Public data only (S&P 500 Yahoo, VIX Cboe), Black-Scholes values."""
import numpy as np

from common import *
from model_options import LABEL, MODEL_NOTE, STRUCTS, outcome, regime_sample

s = regime_sample()
cells = [(t, v) for t in ("bull", "bear") for v in ("low", "mid", "high")]
marks = ["o", "s", "D", "^", "v", "P"]
fills = [D2, D1, D1, "white", "white", INK]
fig, axes = new(FULL, 4.0, ncols=2, sharey=True)
y = np.arange(len(STRUCTS))[::-1]
rec = {}
for j, (t, v) in enumerate(cells):
    g = s[(s.trend == t) & (s.vix_tercile == v)]
    o = {k: outcome(g, k) for k in STRUCTS}
    rec[f"{t}_{v}"] = {k: {"p5": o[k]["p5"], "worst": o[k]["worst"], "worst_date": o[k]["worst_date"],
                           "n": o[k]["n"]} for k in STRUCTS}
    off = (j - 2.5) * 0.11
    for ax, key in zip(axes, ("p5", "worst")):
        ax.plot([o[k][key] for k in STRUCTS], y + off, marks[j], ms=3.2, mfc=fills[j], mec=INK, mew=0.5,
                ls="none", label=f"{t} / {v} VIX (n={len(g):,})")
for ax, ttl in zip(axes, ("5th-percentile day", "Worst day")):
    ax.axvline(0, color=INK, lw=0.5); ax.set_title(ttl, fontsize=8); ax.grid(axis="x", color=D3, lw=0.4)
    ax.set_xlabel("P/L, points at SPX 5,000")
axes[0].set_yticks(y, [LABEL[k] for k in STRUCTS], fontsize=6.5)
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, fontsize=5.4, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 0.045))
fig.suptitle("Modeled next-day short premium: tail losses by regime", fontsize=9)
worst_days = s[[f"{k}_pts" for k in ("strangle", "iron_fly")]].nsmallest(5, "strangle_pts")
record("fig21-03m", cells=rec, worst_strangle_days={str(d.date()): round(float(v), 1)
                                                     for d, v in worst_days.strangle_pts.items()})
fig.tight_layout(rect=(0, 0.13, 1, 1))
save(fig, "fig21-03_tail_losses_by_regime_model", tight=False, source=
     f"S&P 500 from Yahoo Finance; VIX from Cboe. {MODEL_NOTE} Points rescaled to SPX = 5,000. "
     "Note the different x scales.")
